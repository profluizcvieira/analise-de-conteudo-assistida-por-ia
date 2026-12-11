# Análise de Conteúdo Assistida por IA (Bardin)

<p align="center">
  <img src="assets/logo.svg" alt="Logo Guia de Análise de Conteúdo (Bardin)" width="110" />
</p>

Co-piloto metodológico interativo para conduzir pesquisas qualitativas segundo a **Análise de Conteúdo de Laurence Bardin** em suas três fases (**Pré-Análise**, **Exploração do Material** e **Tratamento dos Resultados — Inferência e Interpretação**), desenhado para **pesquisadores experientes** e **estudantes em formação**, em estrita observância à **Portaria CNPq nº 2.664, de 6 de março de 2026** (*Política de Integridade na Atividade Científica*).

> **Princípio fundamental:** Este agente **não realiza a análise de conteúdo no lugar do pesquisador**. Ele atua como **guia estruturado sob supervisão humana contínua (*human-in-the-loop*)**, exigindo enquadramento prévio, emitindo alertas metodológicos críticos quando necessário e solicitando validação explícita em cada etapa — especialmente na confirmação das categorias.

---

## Principais Recursos

* **Dois modos de operação com paridade de rigor metodológico:**
  * **Modo Aluno (Didático):** explica cada conceito de Bardin passo a passo, destaca erros comuns, exemplifica no próprio tema da pesquisa e orienta sobre integridade científica e autoria humana.
  * **Modo Pesquisador (Ágil):** foco operacional e rigor metodológico, com rascunhos estruturados em tabelas, checagens técnicas diretas e ritmo ágil para quem já domina o método manualmente.
* **Enquadramento obrigatório antes de analisar qualquer material:** exige perfil de uso, **Tema**, **Objetivo Geral** e **Objetivos Específicos**.
* **Auditoria explícita de aderência do corpus (`⚠️ ALERTA DE ADERÊNCIA DO CORPUS`):** avalia a pertinência de cada entrevista/documento em relação ao tema e a cada objetivo específico, alertando antes de avançar caso o material não tenha aderência.
* **Estratégia flexível de categorização:** suporta categorias **a priori** (dedutivas), **a posteriori** (indutivas/emergentes) ou **mistas**.
* **Postura crítica ativa na categorização (`⚠️ ALERTA METODOLÓGICO`):** audita os 5 critérios de qualidade de Bardin (*exclusão mútua, homogeneidade, pertinência, objetividade/fidelidade e produtividade*) e alerta sobre erros conceituais/categóricos graves — respeitando sempre a autonomia e a decisão final do pesquisador.
* **Portão crítico de confirmação das categorias:** não avança à Fase 3 sem validação explícita do Quadro Categorial.
* **Elementos visuais sem dependências externas (Python 3 padrão):** gera automaticamente gráficos vetoriais (`SVG`) de frequência, abrangência por participante e mapa de calor Participante × Categoria, além de um **painel HTML interativo offline** com filtros e verbatims.
* **Relatório analítico padrão periódico científico (Markdown):** inclui seção metodológica completa da análise assistida por IA (tipo de pesquisa, corpus, processo em 3 fases, quadro de delimitação **IA × Pesquisador**), **Declaração de Uso de Inteligência Artificial Generativa** alinhada à **Portaria CNPq nº 2.664/2026 (Art. 9º, inciso I)**, **Referências Conceituais e Teóricas Complementares** para aprofundar a interpretação dos dados e Livro de Códigos (*Codebook*).

---

## Instalação no Google Antigravity

### Opção 1 — Instalação rápida (recomendado)

**macOS / Linux:**
```bash
git clone https://github.com/profluizcvieira/analise-de-conteudo-assistida-por-ia.git
cd analise-de-conteudo-assistida-por-ia
chmod +x install.sh
./install.sh
```

**Windows (PowerShell):**
```powershell
git clone https://github.com/profluizcvieira/analise-de-conteudo-assistida-por-ia.git
cd analise-de-conteudo-assistida-por-ia
.\install.ps1
```

### Opção 2 — Instalação manual (via ZIP do GitHub)
1. Clique em **Code → Download ZIP** no GitHub e descompacte a pasta.
2. Copie o conteúdo para a pasta global de plugins do Antigravity:
   * **macOS / Linux:** `~/.gemini/config/plugins/bardin-analise-conteudo/`
   * **Windows:** `%USERPROFILE%\.gemini\config\plugins\bardin-analise-conteudo\`
3. O Antigravity reconhece e ativa o plugin automaticamente na próxima conversa.

### Opção 3 — Uso em um projeto específico
Copie o conteúdo do repositório para `<raiz-do-seu-projeto>/.agents/plugins/bardin-analise-conteudo/`.

---

## Como usar no Antigravity

Abra uma conversa e digite, por exemplo:
* *"Quero iniciar uma Análise de Conteúdo de Bardin no Modo Aluno."*
* *"Quero iniciar uma Análise de Conteúdo de Bardin no Modo Pesquisador."*
* *"Me explique as 3 fases da Análise de Conteúdo de Bardin antes de começar."*

---

## Uso em Outras IAs (Gemini Gems, ChatGPT e Claude)

Para estudantes ou pesquisadores que preferem usar IAs diretamente no navegador, o repositório inclui o arquivo [**`PROMPT_UNIVERSAL_BARDIN.md`**](./PROMPT_UNIVERSAL_BARDIN.md), já adaptado sem comandos internos do Antigravity:

* **Google Gemini (Gems):** cole o conteúdo de `PROMPT_UNIVERSAL_BARDIN.md` nas instruções do Gem e anexe `metodologia-bardin.md` e `template-relatorio.md` como arquivos de conhecimento.
* **ChatGPT (GPT Personalizado / Projetos):** cole nas instruções, anexe `metodologia-bardin.md`, `template-relatorio.md` e `gerar_graficos.py` e ative o **Interpretador de Código** para gerar gráficos e arquivos para download.
* **Claude (Projects):** cole nas instruções do Projeto, anexe os arquivos de referência e mantenha **Artifacts** ativado.
* **Claude Code / Gemini CLI / Codex / Cursor:** a pasta `skills/bardin-analise-conteudo/` segue o padrão aberto de `SKILL.md` e pode ser usada com mínimos ajustes.

---

## Estrutura do Repositório

```text
.
├── README.md                                  # Documentação principal
├── CHANGELOG.md                               # Histórico de versões
├── CITATION.cff                               # Metadados de citação acadêmica (GitHub)
├── LICENSE                                    # Licença MIT
├── .gitignore                                 # Proteção contra commit acidental de entrevistas/dados
├── PROMPT_UNIVERSAL_BARDIN.md                 # Versão multiplataforma (Gemini, ChatGPT, Claude)
├── install.sh                                 # Instalador rápido (macOS / Linux)
├── install.ps1                                # Instalador rápido (Windows PowerShell)
├── plugin.json                                # Manifesto do plugin Antigravity
├── assets/
│   └── logo.svg                               # Ícone vetorial
└── skills/
    └── bardin-analise-conteudo/
        ├── SKILL.md                           # Fluxo guiado completo (3 fases, alertas e CNPq 2.664/2026)
        ├── references/
        │   ├── metodologia-bardin.md          # Referência rápida de Bardin, catálogo de erros e CNPq 2.664/2026
        │   └── template-relatorio.md          # Template de relatório acadêmico padrão periódico científico
        └── scripts/
            └── gerar_graficos.py              # Gerador de gráficos SVG + painel HTML offline (Python 3 stdlib)
```

---

## Integridade Científica e Ética (Portaria CNPq nº 2.664/2026)

* **Anonimização obrigatória:** sempre desidentifique entrevistas (`E1`, `E2`, `E3`...) antes de submetê-las a qualquer ferramenta de IA e **nunca** suba transcrições reais ou dados sensíveis para repositórios públicos do GitHub.
* **Transparência e autoria humana:** conforme a **Portaria CNPq nº 2.664, de 6 de março de 2026** (Art. 9º, inciso I), o uso de ferramentas de IAG deve ser declarado especificando ferramenta e finalidade, é vedada a submissão de texto gerado por IAG como se fosse de autoria humana e a responsabilidade científica, ética e legal permanece integralmente com os autores.

---

## Como Citar

Se este guia apoiar suas aulas ou pesquisas, utilize o botão **"Cite this repository"** no GitHub (gerado a partir de [`CITATION.cff`](./CITATION.cff)) e inclua a declaração metodológica de uso de IA gerada na Seção 2.5 do relatório final.
