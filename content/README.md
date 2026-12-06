# Content

Dars kontenti shu yerda saqlanadi (kod sifatida).

Tuzilma:

```text
content/
  <track>/
    track.yaml
    <module>/
      module.yaml
      <lesson>/
        lesson.mdx
        scene.json
        quiz.yaml
        practice.py
        glossary.yaml
```

Har dars `Savol → Ko'r → Qil → Esla` formatiga amal qiladi.
`practice.py` boshlang'ich kod va tekshiruvlarni, `glossary.yaml` esa dars terminlarini saqlaydi.
`track.yaml` va `module.yaml` katalog nomlari, tartib, sarlavha va nashr holatini belgilaydi.
`lesson.mdx` frontmatter maydonlari va JSON/YAML fayllari uchun umumiy shartnomalar
`packages/content-schema/schemas/` ichida. Hozircha `lesson.mdx` o'zbekcha manba;
tarjima fayllarining joylashuvi keyingi localization vazifasida belgilanadi.

`make import-content` metadata va dars matnini PostgreSQL'ga idempotent yuklaydi.
`content_hash` barcha dars fayllaridan hisoblanadi; scene, quiz va glossary DB importi keyingi M2 vazifalarida.

`make content-lint` JSON Schema, tuzilma, 15 so'zli jumla chegarasi, taqiqlangan
iboralar, glossary ishoralari va `practice.py` sintaksisini tekshiradi.
Glossary ishorasi: `<GlossaryTip term="slug">`. Bitta g'oya, bolalar testi,
klaviatura va pedagogik tasdiq inson review'ini talab qiladi.
Tarjima to'liqligi M2-09 manba formati aniqlanguncha kechiktiriladi.
