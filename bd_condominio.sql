CREATE DATABASE IF NOT EXISTS condominio;
USE condominio;

CREATE TABLE IF NOT EXISTS conta (
    id_conta INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    bloco VARCHAR(10) NULL,           -- NULL se for um síndico externo
    unidade VARCHAR(10) NULL,         -- NULL se for um síndico externo
    is_sindico BOOLEAN DEFAULT FALSE  
);

CREATE TABLE IF NOT EXISTS comunicado (
    id_comunicado INT AUTO_INCREMENT PRIMARY KEY,
    id_criador INT NOT NULL,          
    nome_criador VARCHAR(100) NOT NULL,
    titulo VARCHAR(150) NOT NULL,
    conteudo TEXT NOT NULL,
    segmentacao VARCHAR(20) NOT NULL, 
    id_alvo VARCHAR(10),              
    data_publicacao DATETIME NOT NULL
);


CREATE TABLE IF NOT EXISTS notificacao (
    id_notificacao INT AUTO_INCREMENT PRIMARY KEY,
    id_morador INT NOT NULL,          
    id_comunicado INT NOT NULL,
    data_criacao DATETIME NOT NULL
);

CREATE TABLE IF NOT EXISTS morador (
    id_morador INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    bloco VARCHAR(10) NOT NULL,           
    unidade VARCHAR(10) NOT NULL       
);

INSERT INTO conta (nome, bloco, unidade, is_sindico) VALUES 
('Marta Almeida', 'A', '101', TRUE),       
('João Pereira', 'A', '102', FALSE),      
('Carlos Lage', 'B', '201', FALSE),    
('Tiago Lima', 'B', '202', FALSE);   

INSERT INTO morador (nome, bloco, unidade) VALUES 
('Marta Almeida', 'A', '101'),
('João Pereira', 'A', '102'),
('Carlos Lage', 'B', '201'),
('Tiago Lima', 'B', '202');