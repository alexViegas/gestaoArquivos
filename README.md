# Sistema de Gestão de Arquivos Escolares

Sistema Django para gestão de arquivos escolares (estudantes e servidores): cadastro, localização do
arquivo passivo (número da pasta/caixa), contatos, pendências, contratos, documentos anexados e geração
de capas em PDF.

## Pré-requisitos

- Python 3.10 ou superior
- pip

## Instalação

```bash
git clone https://github.com/alexViegas/gestaoArquivos.git
cd gestaoArquivos

python -m venv venv
# Windows: venv\Scripts\activate      Linux/Mac: source venv/bin/activate

pip install -r requirements.txt

python manage.py migrate
python manage.py createsuperuser      # pede usuário, e-mail e CPF (o CPF é obrigatório e único)
python manage.py runserver
```

- Sistema: http://127.0.0.1:8000/login/
- Administração: http://127.0.0.1:8000/admin/
- Verificação de saúde: http://127.0.0.1:8000/health/

> O banco `db.sqlite3` **não** é versionado (contém dados pessoais). Cada instalação cria o seu com `migrate`.

## Testes

```bash
python manage.py test
```

## Configuração por variáveis de ambiente

| Variável | Padrão | Descrição |
|---|---|---|
| `DJANGO_DEBUG` | `True` | Use `False` em produção |
| `DJANGO_SECRET_KEY` | chave de desenvolvimento | **Obrigatória** quando `DJANGO_DEBUG=False` |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1,[::1]` | Hosts permitidos, separados por vírgula |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | vazio | Ex.: `https://arquivo.escola.gov.br` |
| `DJANGO_TIME_ZONE` | `America/Sao_Paulo` | Fuso horário |

Gerar uma chave secreta:

```bash
python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"
```

## PDF e fontes

As capas usam a fonte DejaVu Sans quando encontrada (pasta `localizador/fonts/`, Linux ou Windows/Arial);
caso contrário usam Helvetica (caracteres fora do Latin-1 são substituídos por `?`). Para resultado idêntico em
qualquer servidor, copie `DejaVuSans.ttf` e `DejaVuSans-Bold.ttf` para `localizador/fonts/`.

## Documentos anexados

Os arquivos ficam em `media/` e são entregues **apenas a usuários logados**, pela rota
`/documento/ver/<id>/` (não existe URL pública `/media/`). Extensões permitidas: pdf, jpg, jpeg, png, doc,
docx, xls, xlsx, odt, ods, txt (máx. 10 MB).

## Estrutura

```
manage.py
requirements.txt
gestao_arquivos_escolares/        # settings, urls, wsgi/asgi
localizador/
├── models.py                     # modelos (numeração de arquivos em LocalizacaoArquivoMixin)
├── forms.py  admin.py  urls.py
├── services/
│   ├── passive_numbers.py        # única implementação da numeração de arquivos passivos
│   └── pdf_covers.py             # geração das capas em PDF
├── utils.py                      # atalhos de compatibilidade -> services/passive_numbers.py
├── views/                        # estudantes, profissionais, documentos, pdf, sistema
└── templates/{localizador,estudantes,profissionais}/
```

## Produção (resumo)

Defina `DJANGO_DEBUG=False`, `DJANGO_SECRET_KEY` e `DJANGO_ALLOWED_HOSTS`; rode
`python manage.py collectstatic`; sirva com gunicorn/uvicorn atrás de nginx (ou use WhiteNoise para os
estáticos) e use HTTPS.
