# API client

`openapi.json` — FastAPI ilovasidan generatsiya qilinadigan OpenAPI 3.x
shartnomasi. U TypeScript client generatsiyasi (M2-10b) uchun manba bo'ladi va
repo ichida saqlanmaydi.

Yaratish:

```bash
make openapi
```

Buyruq `packages/api-client/openapi.json` faylini yozadi. Fayl `.gitignore`
ichida; uni CI yoki lokal client generatsiyasi uchun qayta yaratish mumkin.
