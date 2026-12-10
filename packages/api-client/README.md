# API client

`openapi.json` — FastAPI ilovasidan generatsiya qilinadigan OpenAPI 3.x
shartnomasi. U TypeScript client generatsiyasi uchun manba bo'ladi va repo
ichida saqlanmaydi.

OpenAPI shartnomasini yaratish:

```bash
make openapi
```

TypeScript turlarini yangilash (OpenAPI o'zgargandan keyin):

```bash
cd apps/web
pnpm api:generate
```

Buyruq `apps/web/src/lib/api/schema.d.ts` faylini qayta yozadi. Bu fayl
generatsiya qilinadi va commit qilinadi; qo'lda tahrirlanmaydi.
