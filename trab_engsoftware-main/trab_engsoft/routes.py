from trab_engsoft import app, db_config, servico_de_comunicados
import mysql.connector
from flask import render_template, url_for, request, redirect, session
from datetime import datetime

# Função auxiliar responsável por verificar quem está logado e buscar os seus dados
def obter_usuario_atual():
    # Verifica se existe um 'id_usuario' ativo na sessão atual do navegador
    if 'id_usuario' not in session:
        return None

    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)  # Retornará um dicionario
    cursor.execute("SELECT * FROM usuario WHERE id_usuario = %s", (session['id_usuario'],))
    usuario = cursor.fetchone()  # Extrai o primeiro resultado da consulta com os dados da conta, que deve ser único
    cursor.close()
    conn.close()
    return usuario

#Links diretos para logar como um usuário cadastrado
@app.route('/entrar/<int:id_usuario>')
def entrar(id_usuario):
    #Guarda o número de identificação do usuário na session, memorizando quem está "logado" no sistema
    #Flask controla a session
    session['id_usuario'] = id_usuario

    #O sistema já sabe quem é o morador e então o redireciona para a tela inicial, chamando a rota index()
    return redirect(url_for('index'))


@app.route('/')
def index():
    # Recupera os dados usuario que está "logado"
    usuario = obter_usuario_atual()

    # e acessar o localhost:5000 direto sem estar logado,
    #   o sistema redireciona automaticamente para logar como Síndico
    if not usuario:
        return redirect(url_for('entrar', id_usuario=1))

    # Iniciando as listas que serão passadas para o html
    notificacoes_front = []
    comunicados_front = []
    # Comunicado aberto no momento
    comunicado_ativo = None

    # Captura o parâmetro 'ativo' da URL (ex: localhost:5000/?ativo=15) garantindo que seja um Inteiro.
    id_ativo = request.args.get('ativo', type=int)
    # Busca a lista de notificações pendentes do morador logado
    notificacoes_banco = servico_de_comunicados.listar_notificacoes_morador(usuario['id_usuario'])

    # Cria um Dicionário id_comunicado : id_notificacao oara facilitar a busca de notificação pendente de cada comunicado
    mapa_notificacoes = {n.id_comunicado: n.id_notificacao for n in notificacoes_banco}
    if usuario.get('is_sindico'):
        comunicados_banco = servico_de_comunicados.listar_todos_comunicados()
        # Síndico visualiza todos os comunicados
    else:
        comunicados_banco = servico_de_comunicados.listar_comunicados_morador(usuario['id_usuario'])
        # Morador visualiza apenas os comunicados destinados a ele
    hoje = datetime.today().date()
    meses = ['', 'jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov',
             'dez']  # Alinha os meses com a sua numeração (1-12) para facilitar a formatação da data

    for comunicado in comunicados_banco:
        data_pub = comunicado.data_publicacao
        is_recente = (comunicado.data_publicacao.date() == hoje)  # Verifica se foi publicado hoje
        data_formatada = f"{comunicado.data_publicacao.day:02d} {meses[comunicado.data_publicacao.month]} {comunicado.data_publicacao.year}"
        # Formata a data para o padrão "dd mmm aaaa"
        # Tenta pegar o ID da notificação deste comunicado. 
        id_notificacao_pendente = mapa_notificacoes.get(comunicado.id_comunicado)

        # Monta um dicionário com os dados para a tela exibir
        comunicado_dict = {
            'id_comunicado': comunicado.id_comunicado,
            'nome_criador': comunicado.nome_criador,
            'titulo': comunicado.titulo,
            'conteudo': comunicado.conteudo,
            'segmentacao': comunicado.segmentacao,
            'alvo': comunicado.id_alvo,
            'data_criacao': data_formatada,
            'is_recente': is_recente,
            # Controla se a notificação está pendente (bolinha azul) ou não
            'nao_lido': id_notificacao_pendente is not None,
            # Guarda o id da notificação para apagar quando o morador clicar
            'id_notificacao': id_notificacao_pendente
        }
        # Adiciona este dicionário na lista que será enviada para o HTML
        comunicados_front.append(comunicado_dict)
        # Verifica se um comunicado está sendo solicitado visualizção
        if id_ativo and comunicado_dict['id_comunicado'] == id_ativo:
            # Se este comunnicado for o solicitado, guarda o seu dicionário para exibir na tela de detalhes
            comunicado_ativo = comunicado_dict

    # Passa uma por uma por todas as notificações
    for notificacao in notificacoes_banco:
        # Procura, até encontrar, na lista comunicados_front qual é o aviso que pertence a esta notificação
        comunicado_encontrado = next(
            (com for com in comunicados_front if com['id_comunicado'] == notificacao.id_comunicado), None)
        if comunicado_encontrado:
            # Monta o dicionário da notificação e guarda na lista que vai para a tela.
            notificacoes_front.append({
                'id_notificacao': notificacao.id_notificacao,
                'lida': 0,  # 0 significa que ainda não foi lida
                # Guarda o dicionário do comunicado para quando o morador clicar no ícone do sininho, o html já ter o título 
                #   e o texto prontos para mostrar na hora, sem precisar consultar o banco
                'comunicado': comunicado_encontrado
            })

    # Usa a função do Flask que junta os dados com o html e exibe no navegador
    return render_template(
        'home.html',  # Indica qual é o arquivo de tela que será carregado.
        usuario=usuario,  # Dados de quem está logado
        notificacoes=notificacoes_front,  # Lista de notificações para preencher o menu do sininho
        comunicados=comunicados_front,  # Lista de comunicados formatada para exibir no mural
        comunicado_ativo=comunicado_ativo  # Comunicadoespecífico que deve aparecer aberto na tela
    )

#Rota chamada quando o morador clica em uma notificação dentro do menu do sininho
@app.route('/ler_notificacao/<int:id_notificacao>/<int:id_comunicado>')
def ler_notificacao(id_notificacao, id_comunicado):
    #Apaga essa notificação do banco de dados
    servico_de_comunicados.remover_notificacao(id_notificacao)
    #Redireciona para a tela inicial, mas com o comunicado aberto, usando o parâmetro 'ativo' na URL
    return redirect(url_for('index', ativo=id_comunicado) + '#detalhe')

#Rota que recebe os dados quando a Síndica clica em "Publicar" no formulário.
@app.route('/publicar', methods=['POST'])
def publicar():
    #Descobre quem está tentando publicar.
    usuario = obter_usuario_atual()
    #Se ninguém estiver logado ou se a pessoa não for Síndica,
    #   bloqueia a ação e redireciona para a tela inicial
    if not usuario or not usuario.get('is_sindico'):
        return redirect(url_for('index'))
    #Extrai os dados do formulário
    titulo = (request.form.get('titulo') or '').strip()
    conteudo = (request.form.get('conteudo') or '').strip()
    segmentacao = (request.form.get('tipo_publico') or '').strip()
    #Atribui vazio se não receber nada do front
    if not titulo or not conteudo or segmentacao not in('Todos', 'Bloco', 'Unidade'):
        return redirect(url_for('index') + '#comunicados')
        #Validação de campos
    #Descobre qual é o "alvo" da mensagem com base na escolha acima
    alvo = request.form.get('bloco_destino') if segmentacao == 'Bloco' else request.form.get('unidade_destino') if segmentacao == 'Unidade' else None
    if segmentacao in('Bloco', 'Unidade') and not (alvo or ''):
        return redirect(url_for('index') + '#comunicados')
        #Validação de campos

    #Entrega os dados para o Facade, que distribuirá as responsabilidades
    servico_de_comunicados.publicar_comunicado(
        id_criador=usuario['id_usuario'],
        nome_criador=usuario['nome'],
        titulo=titulo,
        conteudo=conteudo,
        segmentacao=segmentacao,
        id_alvo=alvo
    )
    #Redireciona a Síndica de volta para a tela inicial com o mural de comunicados aberto
    return redirect(url_for('index') + '#comunicados')
