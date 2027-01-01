# Correções aplicadas

Veja a lista completa na resposta do chat. Arquivos a REMOVER do repositório: `REMOVER.txt`.

Após copiar os arquivos para o projeto:

```bash
python manage.py check
python manage.py makemigrations --check --dry-run   # deve informar "No changes detected"
python manage.py migrate
python manage.py test
python manage.py runserver
```
