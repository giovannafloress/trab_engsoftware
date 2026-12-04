CREATE DATABASE IF NOT EXISTS condominio;
USE condominio;

CREATE TABLE IF NOT EXISTS usuario (
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    bloco VARCHAR(1) NULL,           -- NULL se for um síndico externo
    unidade SMALLINT NULL CHECK (unidade BETWEEN 100 AND 399),        -- NULL se for um síndico externo
    is_sindico BOOLEAN DEFAULT FALSE,

    CHECK (is_sindico = TRUE OR (bloco IS NOT NULL AND unidade IS NOT NULL))
);

CREATE TABLE IF NOT EXISTS comunicado (
    id_comunicado INT AUTO_INCREMENT PRIMARY KEY,
    id_criador INT NOT NULL,          
    nome_criador VARCHAR(100) NOT NULL,
    titulo VARCHAR(150) NOT NULL,
    conteudo TEXT NOT NULL,
    segmentacao ENUM('Todos', 'Bloco', 'Unidade') NOT NULL,
    id_alvo VARCHAR(10),
    data_hora_publicacao DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (id_criador) REFERENCES usuario(id_usuario)
);

CREATE TABLE IF NOT EXISTS notificacao (
    id_notificacao INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT NOT NULL, -- Notifica moradores
    id_comunicado INT NOT NULL,
    data_hora_criacao DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario) ON DELETE CASCADE,
    FOREIGN KEY (id_comunicado) REFERENCES comunicado (id_comunicado) ON DELETE CASCADE
);


INSERT INTO usuario (nome, bloco, unidade, is_sindico) VALUES
('Marta Almeida', 'A', 101, TRUE),
('Lucas Pereira', 'A', 102, FALSE),
('Carlos Lage', 'B', 201, FALSE),
('Tiago Lima', 'B', 202, FALSE),
('Bruna Sena', 'C', 102, FALSE);