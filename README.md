# 📦 Portal Flex Boleto Downloader

[PT-BR] Automação em Python utilizando **Playwright** para realizar login, registro de 2ª via, geração de PDFs e compactação automática de boletos bancários no Portal Flex.

[EN] Python automation built with **Playwright** to automate authentication, 2nd-copy registration, PDF downloading, and ZIP compression of bank slips from the Flex portal.

---

## 📌 Funcionalidades / Features

* **Autenticação Automática / Automated Login:** Acesso utilizando credenciais armazenadas em variáveis de ambiente.
* **Tratamento de Pop-ups / Pop-up Handling:** Manipulação assíncrona de novas abas e caixas de diálogo nativas do navegador.
* **Download Automatizado / Automated Downloads:** Captura dos arquivos gerados pelo navegador sem intervenção manual.
* **Arquivamento em Lote / Batch Archiving:** Consolidação dos boletos baixados em um único arquivo `.zip`.
* **Execução Assíncrona / Asynchronous Execution:** Utilização do `asyncio` e Playwright para automatizar o fluxo de navegação.

---

## 🛠️ Tecnologias / Tech Stack

* **Python 3.x**
* **Playwright** — automação do navegador
* **python-dotenv** — gerenciamento de variáveis de ambiente
* **asyncio** — execução assíncrona
* **ZIP** — compactação dos arquivos gerados

---

## ⚙️ Instalação / Installation

### 1. Clonar o repositório / Clone the repository

```bash
git clone https://github.com/IsabelaKalid/cma-flex-boleto-downloader.git
cd cma-flex-boleto-downloader
```

### 2. Criar ambiente virtual / Create a virtual environment

```bash
python -m venv venv
```

No Windows:

```bash
venv\Scripts\activate
```

### 3. Instalar dependências / Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Instalar os navegadores do Playwright / Install Playwright browsers

```bash
playwright install
```

---

## 🔐 Configuração / Configuration

Crie um arquivo `.env` na raiz do projeto:

```env
PORTAL_URL=https://seu-portal.com
PORTAL_FLEX_USER=seu_usuario
PORTAL_FLEX_PASS=sua_senha
OUTPUT_FOLDER=downloads/boletos
```

**Nunca compartilhe o arquivo `.env` ou suas credenciais reais no GitHub.**

Um arquivo `.env.example` está disponível como modelo.

---

## ▶️ Execução / Usage

Execute:

```bash
python cma-flex-boleto-downloader.py
```

O processo realiza o login no portal, executa o fluxo de registro/consulta de boletos, realiza os downloads e consolida os arquivos em um `.zip`.

---

## 🎯 Objetivo / Objective

### 🇧🇷 Português

Automatizar um processo operacional repetitivo de consulta e download de boletos, reduzindo tarefas manuais e centralizando os arquivos gerados em um único pacote.

### 🇺🇸 English

Automate a repetitive operational workflow for querying and downloading bank slips, reducing manual tasks and consolidating generated files into a single package.

---

## ⚠️ Disclaimer

Este projeto foi desenvolvido para fins de demonstração de automação web, RPA e gerenciamento de arquivos.

This project was developed for demonstration purposes, focusing on web automation, RPA, and file management.
