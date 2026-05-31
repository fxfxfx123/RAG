# Local Deployment Notes

These notes record the local setup used while studying and adapting the RAG project.

## Environment Files

Create local environment files from the examples:

```bash
copy .env.example .env
copy backend\.env.example backend\.env
```

Fill in local values for:

- `DASHSCOPE_API_KEY`
- `DASHSCOPE_BASE_URL`
- `RAGFLOW_BASE_URL`
- `RAGFLOW_API_KEY`
- `POSTGRES_PASSWORD`
- `ELASTIC_PASSWORD`

Do not commit `.env` files.

## Backend Startup

```bash
cd backend
docker compose up -d --build
```

Check the API container:

```bash
docker logs -f swxy_api
```

## Frontend Startup

```bash
cd frontend
npm install
npm run dev
```

Open:

```text
http://localhost:5181/
```

## Local Data Policy

Keep source documents, uploads, storage directories, Docker volumes, local databases, and generated logs out of Git. The root `.gitignore` is configured to ignore these files.
