# 🐾 HelpPets API

API REST do **HelpPets**, um app para **denunciar animais em situação de risco** e **aproximar animais de quem quer adotar**. Conecta usuários e ONGs.

## Sumário
[Funcionalidades](#funcionalidades) · [Tecnologias](#tecnologias) · [Estrutura](#estrutura) · [Como rodar](#como-rodar) · [Variáveis de ambiente](#variáveis-de-ambiente) · [Autenticação](#autenticação) · [Endpoints](#endpoints) · [Regras de acesso](#regras-de-acesso) · [Fotos](#envio-de-fotos) · [Deploy](#deploy-no-render)

## Funcionalidades
- Cadastro e login por e-mail, com JWT e rotação de refresh token
- Perfis de usuário e de ONG
- Denúncias com localização, condição do animal e fotos, atendidas por ONGs da região
- Feed paginado e filtrável de animais para adoção
- Solicitações de adoção, aprovadas ou recusadas pela ONG
- Registro de adoções realizadas
- Fotos convertidas para WebP e guardadas no Supabase Storage
- Limite de requisições (rate limiting)

## Tecnologias
Python · Django 6 · Django REST Framework · Simple JWT · django-filter · PostgreSQL (Supabase) ou SQLite · Supabase Storage · Pillow · WhiteNoise · Gunicorn · Render

## Estrutura
```
adocoes/     animais, adoções e solicitações de adoção
denuncias/   denúncias e atendimento
users/       usuários, ONGs, autenticação e comando seed_data
midias/      processamento e upload de fotos
setup/       configurações e rotas principais
build.sh     script de build do Render
```

## Como rodar
Requer **Python 3.12+**.

```bash
git clone https://github.com/rgabzz/Render-HelpPets.git
cd Render-HelpPets

python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Crie um arquivo `.env` na raiz:

```env
SECRET_KEY=troque-por-uma-chave-longa-e-aleatoria
DEBUG=True
```

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

A API fica em `http://127.0.0.1:8000/` e o painel em `/admin/`. Teste com `GET /health/`.

**Dados de teste (somente local):** `python manage.py seed_data`. O comando cria contas com senhas conhecidas, então **nunca o rode em produção**.

## Variáveis de ambiente
| Variável | Para que serve | Padrão |
|---|---|---|
| `SECRET_KEY` | Chave do Django (obrigatória) | nenhum |
| `DEBUG` | `True` só em desenvolvimento | `False` |
| `ALLOWED_HOSTS` | Domínios, separados por vírgula | vazio |
| `RENDER_EXTERNAL_HOSTNAME` | Preenchida pelo Render | nenhum |
| `DATABASE_URL` | PostgreSQL (com SSL) | SQLite local |
| `SUPABASE_URL` | URL do projeto Supabase | vazio |
| `SUPABASE_SECRET_KEY` | Chave secreta do Storage | vazio |
| `SUPABASE_BUCKET` | Bucket das fotos | `animal-photos` |

Sem as variáveis do Supabase, o envio de fotos falha. Como animais e denúncias exigem foto, não será possível criá-los pela API. O bucket precisa ser público.

## Autenticação
| Método | Rota | Descrição |
|---|---|---|
| POST | `/register/` | Cria um usuário comum |
| POST | `/login/` | Recebe `email` e `password`; devolve `access` e `refresh` |
| POST | `/login/refresh/` | Recebe `refresh`; devolve um novo par |

Cadastro:
```json
{
  "email": "ana@example.com",
  "username": "ana",
  "password": "uma-senha-forte",
  "first_name": "Ana",
  "last_name": "Silva",
  "genero": "feminino",
  "nascimento": "2000-05-10",
  "telefone": "84999999999",
  "cpf": "00000000000",
  "estado": "RN",
  "cidade": "Apodi"
}
```

Nas rotas protegidas, envie `Authorization: Bearer <access>`. O `access` dura 30 minutos e o `refresh`, 7 dias. Cada `refresh` só pode ser usado uma vez.

## Endpoints
Todos abaixo exigem autenticação.

| Recurso | Rota | Métodos |
|---|---|---|
| Usuários | `/users/`, `/users/{id}/` | GET, PATCH, DELETE |
| Meu perfil | `/users/me/` | GET, PATCH |
| ONGs | `/ongs/`, `/ongs/{id}/` | GET, POST, PUT, PATCH, DELETE |
| Animais | `/animais/`, `/animais/{id}/` | GET, POST, PUT, PATCH, DELETE |
| Adoções | `/adocoes/`, `/adocoes/{id}/` | GET, POST, PUT, PATCH, DELETE |
| Solicitações | `/solicitacoes-adocao/`, `.../{id}/` | GET, POST, PATCH, DELETE |
| Denúncias | `/denuncias/`, `/denuncias/{id}/` | GET, POST, PUT, PATCH, DELETE |

### Filtros
- Animais: `especie`, `raca`, `ong`, `status_adocao`, `cidade`, `page`, `page_size` (padrão 20, máximo 50)
- Denúncias: `cidade`, `status`, `usuario_id`
- Solicitações: `animal`, `status`

Exemplo: `GET /animais/?status_adocao=disponivel&cidade=Apodi&page=1`

## Regras de acesso
| Recurso | Regra |
|---|---|
| Usuários | Cada um vê e altera o próprio perfil; admin vê todos |
| ONGs | Autenticados consultam; só admin cria; dono ou admin altera e apaga |
| Animais | ONG ou admin cria; ONG dona ou admin edita; ONG dona só apaga se estiver `disponivel` |
| Adoções | ONG ou admin cria; ONG vê as suas, usuário vê as dele; só admin altera e apaga |
| Solicitações | Usuário cria e cancela enquanto `pendente`; ONG dona aprova ou recusa |
| Denúncias | Usuário vê as dele; ONG vê as da sua cidade, as que assumiu e as que criou; admin vê todas |

Para criar uma ONG, um admin define o `tipo` do usuário como `ong` e cria o perfil de ONG.

**Fluxo da denúncia:** `aberto` → `atendimento` → `finalizado`. O autor edita ou apaga só enquanto está `aberto` e não altera o status.

**Adoção:** `status_adocao` pode ser `disponivel`, `em_processo` ou `adotado`. Aprovar uma solicitação não muda o status do animal automaticamente.

## Envio de fotos
Use `multipart/form-data`, repetindo o campo `fotos` para cada arquivo.

- De 1 a 4 fotos na criação, e no máximo 4 por registro
- JPEG, PNG ou WebP, até 10 MB cada (HEIC não é aceito)
- Redimensionadas para até 1600 px, convertidas para WebP e sem metadados
- Na edição, as novas fotos são adicionadas às existentes

```bash
curl -X POST http://127.0.0.1:8000/animais/ \
  -H "Authorization: Bearer $TOKEN" \
  -F "nome=Rex" -F "especie=Cachorro" \
  -F "descricao=Dócil e brincalhão" \
  -F "status_adocao=disponivel" \
  -F "fotos=@rex.jpg"
```

Mais detalhes de campos e respostas estão nos arquivos `rotas_api.txt` de cada app.

## Deploy no Render
- **Build command:** `./build.sh`
- **Start command:** `gunicorn setup.wsgi:application`
- Configure as variáveis de ambiente, com `DEBUG=False`.

## Melhorias planejadas
- [ ] Testes automatizados
- [ ] Documentação OpenAPI/Swagger
- [ ] Restringir o CORS às origens do app
- [ ] Remoção de fotos pela API

## Licença
Software proprietário. Todos os direitos reservados. Veja LICENSE.

## Autores
**Riedson Gabriel** · [GitHub](https://github.com/rgabzz) · [LinkedIn](https://www.linkedin.com/in/riedson-gabriel-pereira-brasil-monteiro-081a9637a/) \
**Francisco Milton** · [GitHub](https://github.com/MiltonHolanda)
