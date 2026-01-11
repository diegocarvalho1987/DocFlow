# DocFlow - TODO Checklist

## ✅ CONCLUÍDO

### Código Base
- [x] Estrutura de pastas criada
- [x] Código sanitizado (sem dados sensíveis)
- [x] Comentários traduzidos para inglês
- [x] Módulo printer.py multiplataforma
- [x] Validação de impressoras multiplataforma
- [x] Abertura de pastas multiplataforma
- [x] Defaults genéricos (sem caminhos Windows)

### Segurança Crítica
- [x] Armazenamento seguro de senhas (keyring)
- [x] Permissões de arquivo seguras (600)
- [x] Sanitização de logs
- [x] Backups sem dados sensíveis
- [x] Módulo de validação de inputs criado
- [x] requirements.txt atualizado

### Documentação de Segurança
- [x] SECURITY_AUDIT.md
- [x] SECURITY_FIXES.md
- [x] SECURITY_IMPLEMENTATION.md

---

## ❌ PENDENTE

### 1. Documentação Principal (PRIORIDADE ALTA)
- [ ] **README.md profissional em inglês**
  - Overview do projeto
  - The Problem / The Solution
  - Key Features
  - Technical Highlights
  - How It Works (com diagrama Mermaid)
  - Technologies Used
  - Installation & Setup
  - Results/Metrics (se tiver)
  - Screenshots placeholders

- [ ] **Diagrama Mermaid do fluxo completo**
  - Email → Filter → Extract → Parse → Route → Report → Print

- [ ] **Descrição curta para Upwork** (2-3 frases)
  - Para usar no portfólio

- [ ] **Lista de screenshots sugeridos**
  - O que capturar de cada tela

### 2. Internacionalização da GUI (PRIORIDADE MÉDIA)
- [ ] **help_view.py** - Traduzir texto de ajuda para inglês
- [ ] **config_view.py** - Traduzir labels e mensagens
- [ ] **main_view.py** - Verificar se há textos em português
- [ ] **remetentes_view.py** - Traduzir textos

### 3. Integração de Validação (PRIORIDADE MÉDIA)
- [ ] **config_view.py** - Adicionar validação de email ao salvar
- [ ] **config_view.py** - Adicionar validação de CNPJ
- [ ] **config_view.py** - Adicionar validação de paths
- [ ] **remetentes_view.py** - Validar emails ao adicionar
- [ ] **gmail_processor.py** - Validar tamanho de arquivos XML/PDF

### 4. Arquivos de Projeto (PRIORIDADE BAIXA)
- [ ] **.gitignore** - Criar arquivo para ignorar arquivos sensíveis
- [ ] **LICENSE** - Escolher e adicionar licença (MIT? Apache? Proprietary?)
- [ ] **CHANGELOG.md** - Histórico de versões (opcional)
- [ ] **CONTRIBUTING.md** - Guia de contribuição (se for open source)

### 5. Melhorias Opcionais (PRIORIDADE BAIXA)
- [ ] **Testes básicos** - Unit tests para módulos críticos
- [ ] **app.spec atualizado** - Para PyInstaller com novo nome
- [ ] **Verificar imports** - Testar se todos os imports funcionam
- [ ] **Corrigir help_view.py** - Linha 49 parece incompleta (subprocess.run)

### 6. Documentação Adicional (OPCIONAL)
- [ ] **ARCHITECTURE.md** - Explicação da arquitetura MVC
- [ ] **DEPLOYMENT.md** - Guia de instalação e deploy
- [ ] **API_DOCS.md** - Documentação das funções principais
- [ ] **PORTABILITY.md** - Guia de compatibilidade multiplataforma

---

## 🎯 PRIORIDADES RECOMENDADAS

### Para Portfólio (URGENTE)
1. ✅ Código pronto
2. ✅ Segurança implementada
3. ❌ **README.md profissional** ← PRÓXIMO
4. ❌ **Diagrama Mermaid**
5. ❌ **Descrição para Upwork**

### Para Funcionalidade Completa
1. ❌ Traduzir GUI para inglês
2. ❌ Integrar validação de inputs
3. ❌ Corrigir help_view.py (linha 49)

### Para Projeto Profissional
1. ❌ .gitignore
2. ❌ LICENSE
3. ❌ Testes básicos

---

## 📝 NOTAS

### Arquivos que Precisam Atenção

1. **help_view.py linha 49:**
   ```python
   else:  # Linux and others
       # FALTA: subprocess.run(['xdg-open', logs_dir])
   ```

2. **config_view.py:**
   - Textos em português (linhas 8-19)
   - Botões em português
   - Falta validação de inputs

3. **help_view.py:**
   - Todo o texto de ajuda está em português
   - Precisa tradução completa

4. **views em geral:**
   - Muitos textos ainda em português
   - Mensagens de status em português

---

## ⏱️ ESTIMATIVA DE TEMPO

- **README.md + Diagrama:** 1-2 horas
- **Tradução GUI:** 2-3 horas
- **Integração Validação:** 1-2 horas
- **Arquivos de Projeto:** 30 minutos
- **Testes:** 2-3 horas (opcional)

**Total estimado:** 6-10 horas para completar tudo

---

## 🚀 PRÓXIMO PASSO SUGERIDO

**Criar README.md profissional em inglês** - É o mais importante para o portfólio!


