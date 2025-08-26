# Registro de Links (Flask)

Aplicativo web simples para organizar links visitados ou a visitar, com campos de **título, site, duração, URL, descrição (sobre), data de visualização, notas pessoais e status** (visualizado / não visualizado).

## Stack
- Flask + SQLAlchemy + Flask-WTF
- Bootstrap 5 (CDN) + Bootstrap Icons
- SQLite (arquivo `app/app.db`)

## Rodando localmente

Requisitos: Python 3.11+

```bash
cd links_app
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

Abra: http://127.0.0.1:5000

## Funcionalidades
- CRUD completo de links
- Busca + filtros por status e intervalo de datas (DD/MM/AAAA)
- Alternar status com **switch** inline
- Exportar CSV e JSON
- Importar CSV (com relatório de erros/linhas ignoradas)
- Duplicar registro
- Copiar URL para área de transferência
- Paginação (12 por página)
- Tema claro/escuro (persistido via localStorage)

## Estrutura
```
links_app/
  app/
    __init__.py
    models.py
    forms.py
    routes/
      links.py
    templates/
      base.html
      links/
        list.html
        form.html
        import.html
    static/
      css/main.css
      js/main.js
  config.py
  run.py
  requirements.txt
  README.md
```

## CSV de exemplo

Baixe um export, edite e reimporte. Cabeçalhos esperados:
```
titulo,site,duracao,url,sobre,data_visualizacao,notas,status
```

**Observação:** `data_visualizacao` usa `DD/MM/AAAA` e `status` aceita `NAO_VISUALIZADO` ou `VISUALIZADO`.
