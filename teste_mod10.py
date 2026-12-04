import unittest
from unittest.mock import MagicMock, patch
from datetime import datetime

import trab_engsoft
import trab_engsoft.routes as app_routes
from trab_engsoft.comunicado import Comunicado
from trab_engsoft.notificacao import Notificacao
from trab_engsoft.segmentacao import Segmentacao
from trab_engsoft.publicador_de_comunicados import Publicador_de_Comunicados
from trab_engsoft.servico_notificacoes import Servico_de_Notificacoes
from trab_engsoft.servico_comunicados import Servico_de_Comunicados
from trab_engsoft.repositorio_comunicado import Repositorio_Comunicado
from trab_engsoft.repositorio_morador import Repositorio_Morador


class TestModuloT10(unittest.TestCase):
    """Suíte de testes automatizados do Módulo T10 (US46, US47, US48 e US49)."""

    def setUp(self):
        # Objetos mocks para isolar o banco de dados MySQL (espelhando bd_condominio.sql)
        # Usuários de referência:
        # 1: Marta Almeida (A-101, síndica)
        # 2: Lucas Pereira (A-102, morador)
        # 3: Carlos Lage   (B-201, morador)
        # 4: Tiago Lima    (B-202, morador)
        # 5: Bruna Sena    (C-102, morador)
        self.mock_repo_comunicado = MagicMock()

        def simular_salvar_comunicado(comunicado):
            comunicado.id_comunicado = 1

        self.mock_repo_comunicado.salvar_comunicado.side_effect = simular_salvar_comunicado

        self.mock_repo_morador = MagicMock()
        self.mock_repo_morador.obter_todos_ids_moradores.return_value = [2, 3, 4, 5]
        self.mock_repo_morador.obter_ids_moradores_por_bloco.side_effect = (
            lambda bloco: [2] if bloco == "A" else ([3, 4] if bloco == "B" else ([5] if bloco == "C" else []))
        )
        self.mock_repo_morador.obter_ids_moradores_por_unidade.side_effect = (
            lambda unidade: [2] if unidade == "A-102" else ([2, 5] if unidade == "102" else [])
        )

        self.mock_repo_notificacao = MagicMock()

        # Instanciação das classes reais da arquitetura (Observer + Facade)
        self.publicador = Publicador_de_Comunicados()
        self.servico_notificacoes = Servico_de_Notificacoes(
            publicador=self.publicador,
            repositorio_morador=self.mock_repo_morador,
            repositorio_notificacao=self.mock_repo_notificacao,
        )
        self.servico_comunicados = Servico_de_Comunicados(
            repositorio_comunicado=self.mock_repo_comunicado,
            publicador_de_comunicados=self.publicador,
            servico_de_notificacoes=self.servico_notificacoes,
        )

        # Cliente de testes das rotas Flask
        trab_engsoft.app.config["TESTING"] = True
        self.client = trab_engsoft.app.test_client()

    # ==================== US46 - PUBLICAÇÃO DE COMUNICADOS ====================

    def test_ct01_publicar_comunicado_valido(self):
        """CT01 (US46/AC1): Publicação válida registra data/hora e atualiza o Publicador."""
        self.servico_comunicados.publicar_comunicado(
            id_criador=1,
            nome_criador="Marta Almeida",
            titulo="Manutenção do Elevador",
            conteudo="Manutenção das 9h às 12h.",
            segmentacao="Todos",
            id_alvo=None,
        )
        self.mock_repo_comunicado.salvar_comunicado.assert_called_once()
        comunicado = self.publicador.get_state()
        self.assertIsInstance(comunicado, Comunicado)
        self.assertEqual(comunicado.titulo, "Manutenção do Elevador")
        self.assertEqual(comunicado.segmentacao, "Todos")
        self.assertRegex(
            comunicado.data_publicacao,
            r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$",
        )

    def test_ct02_controle_acesso_publicacao(self):
        """CT02 (US46/AC1 - RNF): Bloqueia publicação por morador comum ou sem autenticação."""
        morador = {
            "id_usuario": 2,
            "nome": "Lucas Pereira",
            "bloco": "A",
            "unidade": 102,
            "is_sindico": False,
        }
        payload = {
            "titulo": "Teste de Permissão",
            "conteudo": "Tentativa não autorizada.",
            "tipo_publico": "Todos",
        }
        with patch.object(app_routes, "obter_usuario_atual", return_value=morador), \
             patch.object(app_routes, "servico_de_comunicados") as mock_facade:
            resp_morador = self.client.post("/publicar", data=payload)
            self.assertEqual(resp_morador.status_code, 302)
            mock_facade.publicar_comunicado.assert_not_called()

        with patch.object(app_routes, "servico_de_comunicados") as mock_facade:
            resp_anonimo = self.client.post("/publicar", data=payload)
            self.assertEqual(resp_anonimo.status_code, 302)
            mock_facade.publicar_comunicado.assert_not_called()

    def test_ct03_rota_publicar_campos_vazios(self):
        """CT03 (US46/AC2): Rota /publicar bloqueia título vazio, conteúdo vazio ou alvo vazio."""
        sindica = {
            "id_usuario": 1,
            "nome": "Marta Almeida",
            "bloco": "A",
            "unidade": 101,
            "is_sindico": True,
        }
        casos_invalidos = [
            {"titulo": "", "conteudo": "Texto", "tipo_publico": "Todos"},
            {"titulo": "Aviso", "conteudo": "", "tipo_publico": "Todos"},
            {"titulo": "Aviso", "conteudo": "Texto", "tipo_publico": "Unidade", "unidade_destino": ""},
        ]
        with patch.object(app_routes, "obter_usuario_atual", return_value=sindica), \
             patch.object(app_routes, "servico_de_comunicados") as mock_facade:
            for dados in casos_invalidos:
                resp = self.client.post("/publicar", data=dados)
                self.assertEqual(resp.status_code, 302)
            mock_facade.publicar_comunicado.assert_not_called()

    def test_ct04_publicar_campos_apenas_espacos(self):
        """CT04 (US46/AC2): Rota /publicar deve recusar título e conteúdo compostos só por espaços."""
        sindica = {
            "id_usuario": 1,
            "nome": "Marta Almeida",
            "bloco": "A",
            "unidade": 101,
            "is_sindico": True,
        }
        with patch.object(app_routes, "obter_usuario_atual", return_value=sindica), \
             patch.object(app_routes, "servico_de_comunicados") as mock_facade:
            self.client.post(
                "/publicar",
                data={
                    "titulo": "   ",
                    "conteudo": "   ",
                    "tipo_publico": "Todos",
                },
            )
            mock_facade.publicar_comunicado.assert_not_called()

    def test_ct05_facade_rejeita_campos_vazios(self):
        """CT05 (US46/AC2): Facade deve recusar publicação com título ou conteúdo vazios."""
        with self.assertRaises(ValueError):
            self.servico_comunicados.publicar_comunicado(
                id_criador=1,
                nome_criador="Marta Almeida",
                titulo="",
                conteudo="",
                segmentacao="Todos",
                id_alvo=None,
            )

    # ==================== US47 - SEGMENTAÇÃO DE DESTINATÁRIOS ====================

    def test_ct06_segmentacao_todos_exclui_sindico(self):
        """CT06 (US47/AC1): Opção 'Todos' notifica todos os moradores e exclui o síndico."""
        with patch("trab_engsoft.repositorio_morador.mysql.connector.connect") as mock_connect:
            mock_conn = MagicMock()
            mock_cursor = MagicMock()
            mock_cursor.fetchall.return_value = [(2,), (3,), (4,), (5,)]
            mock_conn.cursor.return_value = mock_cursor
            mock_connect.return_value = mock_conn

            repo = Repositorio_Morador({"host": "localhost"})
            ids_retornados = repo.obter_todos_ids_moradores()
            self.assertEqual(ids_retornados, [2, 3, 4, 5])
            sql_executado = mock_cursor.execute.call_args[0][0]
            self.assertIn("is_sindico = FALSE", sql_executado)

        self.servico_comunicados.publicar_comunicado(
            id_criador=1,
            nome_criador="Marta Almeida",
            titulo="Aviso Geral",
            conteudo="Dedetização no sábado.",
            segmentacao="Todos",
            id_alvo=None,
        )
        self.assertEqual(self.mock_repo_notificacao.salvar_notificacao.call_count, 4)
        ids_notificados = [
            c.args[0].id_morador
            for c in self.mock_repo_notificacao.salvar_notificacao.call_args_list
        ]
        self.assertEqual(ids_notificados, [2, 3, 4, 5])

    def test_ct07_segmentacao_usando_enum(self):
        """CT07 (US47/AC1): Deve aceitar o enum Segmentacao definido na arquitetura."""
        self.servico_comunicados.publicar_comunicado(
            id_criador=1,
            nome_criador="Marta Almeida",
            titulo="Assembleia Geral",
            conteudo="Reunião às 19h no salão de festas.",
            segmentacao=Segmentacao.TODOS,
            id_alvo=None,
        )
        self.assertEqual(self.mock_repo_notificacao.salvar_notificacao.call_count, 4)

    def test_ct08_segmentacao_bloco_valido_e_inexistente(self):
        """CT08 (US47/AC2): Bloco válido notifica seus moradores; bloco inexistente não gera erro."""
        self.servico_comunicados.publicar_comunicado(
            id_criador=1,
            nome_criador="Marta Almeida",
            titulo="Limpeza Bloco B",
            conteudo="Lavagem das escadas às 14h.",
            segmentacao="Bloco",
            id_alvo="B",
        )
        self.assertEqual(self.mock_repo_notificacao.salvar_notificacao.call_count, 2)
        ids_notificados = [
            c.args[0].id_morador
            for c in self.mock_repo_notificacao.salvar_notificacao.call_args_list
        ]
        self.assertEqual(ids_notificados, [3, 4])

        self.servico_comunicados.publicar_comunicado(
            id_criador=1,
            nome_criador="Marta Almeida",
            titulo="Aviso Bloco Z",
            conteudo="Teste de contorno.",
            segmentacao="Bloco",
            id_alvo="Z",
        )
        self.assertEqual(self.mock_repo_notificacao.salvar_notificacao.call_count, 2)

    def test_ct09_segmentacao_unidade_formatos(self):
        """CT09 (US47/AC3): Repositorio_Morador aceita os formatos 'A-102' e '102'."""
        with patch("trab_engsoft.repositorio_morador.mysql.connector.connect") as mock_connect:
            mock_conn = MagicMock()
            mock_cursor = MagicMock()
            mock_cursor.fetchall.side_effect = [[(2,)], [(2,), (5,)]]
            mock_conn.cursor.return_value = mock_cursor
            mock_connect.return_value = mock_conn

            repo = Repositorio_Morador({"host": "localhost"})

            self.assertEqual(repo.obter_ids_moradores_por_unidade("A-102"), [2])
            mock_cursor.execute.assert_called_with(
                "SELECT id_usuario FROM usuario WHERE bloco = %s AND unidade = %s AND is_sindico = FALSE",
                ("A", "102"),
            )

            self.assertEqual(repo.obter_ids_moradores_por_unidade("102"), [2, 5])
            mock_cursor.execute.assert_called_with(
                "SELECT id_usuario FROM usuario WHERE unidade = %s AND is_sindico = FALSE",
                ("102",),
            )

    def test_ct10_segmentacao_unidade_alvo_nulo_facade(self):
        """CT10 (US47/AC3): Segmentação 'Unidade' com id_alvo=None no Facade deve gerar ValueError."""
        with patch("trab_engsoft.repositorio_morador.mysql.connector.connect") as mock_connect:
            mock_connect.return_value = MagicMock()
            repo_morador_real = Repositorio_Morador({"host": "localhost"})
            pub = Publicador_de_Comunicados()
            serv_notif = Servico_de_Notificacoes(
                pub, repo_morador_real, self.mock_repo_notificacao
            )
            serv_com = Servico_de_Comunicados(
                self.mock_repo_comunicado, pub, serv_notif
            )

            with self.assertRaises(ValueError):
                serv_com.publicar_comunicado(
                    id_criador=1,
                    nome_criador="Marta Almeida",
                    titulo="Aviso Individual",
                    conteudo="Encomenda disponível na portaria.",
                    segmentacao="Unidade",
                    id_alvo=None,
                )

    # ==================== US48 - CONSULTA DE COMUNICADOS ====================

    def test_ct11_filtro_visibilidade_morador_e_usuario_inexistente(self):
        """CT11 (US48/AC1): Morador vê apenas avisos destinados a ele; usuário inexistente retorna []."""
        with patch("trab_engsoft.repositorio_comunicado.mysql.connector.connect") as mock_connect:
            mock_conn = MagicMock()
            mock_cursor = MagicMock()
            mock_cursor.fetchone.side_effect = [("A", 102), None]
            mock_cursor.fetchall.return_value = [
                (2, 1, "Marta Almeida", "Aviso Bloco A", "Texto", "Bloco", "A", datetime(2026, 12, 3, 10, 0, 0)),
            ]
            mock_conn.cursor.return_value = mock_cursor
            mock_connect.return_value = mock_conn

            repo = Repositorio_Comunicado({"host": "localhost"})

            comunicados = repo.listar_comunicados_morador(2)
            self.assertEqual(len(comunicados), 1)
            sql_executado, params = mock_cursor.execute.call_args[0]
            self.assertIn("segmentacao = 'Todos'", sql_executado)
            self.assertIn("segmentacao = 'Bloco'", sql_executado)
            self.assertIn("segmentacao = 'Unidade'", sql_executado)
            self.assertEqual(params, ("A", "A-102", 102))

            self.assertEqual(repo.listar_comunicados_morador(999), [])

    def test_ct12_ordenacao_cronologica_decrescente(self):
        """CT12 (US48/AC2): Comunicados retornados em ordem cronológica decrescente."""
        with patch("trab_engsoft.repositorio_comunicado.mysql.connector.connect") as mock_connect:
            mock_conn = MagicMock()
            mock_cursor = MagicMock()
            mock_cursor.fetchone.return_value = ("A", 102)
            dt_recente = datetime(2026, 12, 3, 10, 0, 0)
            dt_antigo = datetime(2026, 12, 1, 8, 30, 0)
            mock_cursor.fetchall.return_value = [
                (2, 1, "Marta Almeida", "Mais Recente", "Texto 2", "Bloco", "A", dt_recente),
                (1, 1, "Marta Almeida", "Mais Antigo", "Texto 1", "Todos", None, dt_antigo),
            ]
            mock_conn.cursor.return_value = mock_cursor
            mock_connect.return_value = mock_conn

            repo = Repositorio_Comunicado({"host": "localhost"})
            comunicados = repo.listar_comunicados_morador(2)

            sql_executado, _ = mock_cursor.execute.call_args[0]
            self.assertIn("ORDER BY data_hora_publicacao DESC", sql_executado)
            self.assertGreater(comunicados[0].data_publicacao, comunicados[1].data_publicacao)

    def test_ct13_tag_recente_comunicado_do_dia(self):
        """CT13 (US48/AC3): Comunicado publicado hoje recebe is_recente=True na rota principal."""
        morador = {
            "id_usuario": 2,
            "nome": "Lucas Pereira",
            "bloco": "A",
            "unidade": 102,
            "is_sindico": False,
        }
        c_hoje = Comunicado(1, "Marta Almeida", "Aviso de Hoje", "Texto", "Todos", None, datetime.now())
        c_hoje.id_comunicado = 10
        c_antigo = Comunicado(1, "Marta Almeida", "Aviso Antigo", "Texto", "Todos", None, datetime(2025, 10, 1, 10, 0, 0))
        c_antigo.id_comunicado = 9

        with patch.object(app_routes, "obter_usuario_atual", return_value=morador), \
             patch.object(app_routes, "servico_de_comunicados") as mock_facade, \
             patch.object(app_routes, "render_template", return_value="OK") as mock_render:
            mock_facade.listar_notificacoes_morador.return_value = []
            mock_facade.listar_comunicados_morador.return_value = [c_hoje, c_antigo]

            resposta = self.client.get("/")
            self.assertEqual(resposta.status_code, 200)
            comunicados_front = mock_render.call_args.kwargs["comunicados"]
            self.assertTrue(comunicados_front[0]["is_recente"])
            self.assertFalse(comunicados_front[1]["is_recente"])

    # ==================== US49 - NOTIFICAÇÕES E PADRÃO OBSERVER ====================

    def test_ct14_observer_gera_notificacoes_automaticamente(self):
        """CT14 (US49/AC1): Publicação aciona Observer e persiste notificações internas."""
        self.assertIn(self.servico_notificacoes, self.publicador.observers)
        self.servico_comunicados.publicar_comunicado(
            id_criador=1,
            nome_criador="Marta Almeida",
            titulo="Piscina Interditada",
            conteudo="Manutenção preventiva.",
            segmentacao="Todos",
            id_alvo=None,
        )
        self.assertEqual(self.mock_repo_notificacao.salvar_notificacao.call_count, 4)
        notificacoes_salvas = [
            c.args[0]
            for c in self.mock_repo_notificacao.salvar_notificacao.call_args_list
        ]
        self.assertTrue(
            all(isinstance(n, Notificacao) and n.id_comunicado == 1 for n in notificacoes_salvas)
        )
        self.assertEqual([n.id_morador for n in notificacoes_salvas], [2, 3, 4, 5])

    def test_ct15_clicar_notificacao_abre_detalhes_e_remove(self):
        """CT15 (US49/AC2): Clicar na notificação remove-a e abre os detalhes do comunicado."""
        morador = {
            "id_usuario": 2,
            "nome": "Lucas Pereira",
            "bloco": "A",
            "unidade": 102,
            "is_sindico": False,
        }
        c5 = Comunicado(1, "Marta Almeida", "Aviso 5", "Conteúdo completo", "Todos", None, datetime.now())
        c5.id_comunicado = 5

        with patch.object(app_routes, "servico_de_comunicados") as mock_facade:
            resp_click = self.client.get("/ler_notificacao/10/5")
            mock_facade.remover_notificacao.assert_called_once_with(10)
            self.assertEqual(resp_click.status_code, 302)
            self.assertIn("ativo=5#detalhe", resp_click.headers["Location"])

        with patch.object(app_routes, "obter_usuario_atual", return_value=morador), \
             patch.object(app_routes, "servico_de_comunicados") as mock_facade, \
             patch.object(app_routes, "render_template", return_value="OK") as mock_render:
            mock_facade.listar_notificacoes_morador.return_value = []
            mock_facade.listar_comunicados_morador.return_value = [c5]

            resp_detalhe = self.client.get("/?ativo=5")
            self.assertEqual(resp_detalhe.status_code, 200)
            comunicado_ativo = mock_render.call_args.kwargs["comunicado_ativo"]
            self.assertIsNotNone(comunicado_ativo)
            self.assertEqual(comunicado_ativo["id_comunicado"], 5)

if __name__ == "__main__":
    unittest.main(verbosity=2)