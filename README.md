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
| `DJANGO_SECRET_KEY` | gerada em `.chave_desenvolvimento` | **Obrigatória** quando `DJANGO_DEBUG=False` |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1,[::1]` | Hosts permitidos, separados por vírgula |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | vazio | Ex.: `https://arquivo.escola.gov.br` |
| `DJANGO_TIME_ZONE` | `America/Cuiaba` | Fuso horário (Mato Grosso) |
| `DJANGO_HTTPS` | `False` | Use `True` quando o site for acessado por https |

As variáveis podem ficar em um arquivo `.env` na raiz: copie o modelo `.env.example`. O `.env` não vai para o Git.

Gerar uma chave secreta:

```bash
python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"
```

## Perfis de acesso

Os perfis são grupos do Django, criados pelo `migrate`. O superusuário atribui o perfil em `/admin/`, no campo
"Grupos" do usuário.

| Perfil | Consultar e gerar capas | Cadastrar e editar | Excluir |
|---|---|---|---|
| Sem perfil ou `Consulta` | sim | não | não |
| `Secretaria` | sim | sim | só contatos e pendências |
| `Administrador` | sim | sim | sim |
| Superusuário | sim | sim | sim, e gerencia usuários |

Para mudar o que um perfil permite, edite o grupo em `/admin/`. Um usuário com situação "Inativo" não entra no
sistema. Um usuário que já cadastrou alunos ou servidores não pode ser apagado: marque-o como inativo.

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
gestao_arquivos_escolares/   # settings, urls, wsgi/asgi
localizador/                 # base comum: usuários, perfis, numeração, busca/paginação, capas em PDF, login
estudantes/                  # alunos, contatos e pendências
profissionais/               # servidores e contratos
documentos/                  # arquivos anexados
```

As tabelas mantêm o prefixo `localizador_`, de quando havia um app só, para preservar os dados existentes.

## Atualizar uma instalação existente

Faça uma cópia do `db.sqlite3` e da pasta `media/` antes. Depois:

```bash
pip install -r requirements.txt
python manage.py migrate
```

Em seguida, atribua um perfil a cada usuário em `/admin/`: sem perfil, ele só consulta.

## Produção

1. Copie `.env.example` para `.env` e preencha `DJANGO_SECRET_KEY` e `DJANGO_ALLOWED_HOSTS`.
2. Rode `python manage.py migrate` e `python manage.py collectstatic`. O WhiteNoise serve os estáticos; não é
   preciso configurar nginx para eles.
3. Suba com um servidor WSGI, por exemplo:
   - Linux: `pip install gunicorn` e `gunicorn gestao_arquivos_escolares.wsgi`
   - Windows: `pip install waitress` e `waitress-serve gestao_arquivos_escolares.wsgi:application`
4. Use https e defina `DJANGO_HTTPS=True` e `DJANGO_CSRF_TRUSTED_ORIGINS`.
