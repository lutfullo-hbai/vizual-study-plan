# Laboratoriya yaratish qo'llanmasi

Lablar `content/labs/<slug>/lab.yaml` fayllarida deklaratsiya qilinadi va
`make import-labs` orqali DBga yuklanadi (idempotent: qayta import
lab/qadamlarni yangilaydi, mavjud submissionlar saqlanadi).

## Format

```yaml
slug: py-variables
title: O'zgaruvchilar bilan ishlash
module: {track: ai-basics, module: dasturlash-asoslari}
difficulty: beginner          # beginner | intermediate | advanced
runner_kind: pyodide          # pyodide | terminal
steps:
  - instruction: yosh o'zgaruvchisiga 12 yozing
    checker:
      starter_code: "# yosh = \n"
      tests:
        - name: yosh 12 ga teng
          code: assert yosh == 12
      hints:
        - Qiymatni o'zgaruvchiga yozish uchun = belgisidan foydalaning.
```

- `module` — lab biriktiriladigan katalog moduli (avval import qilingan bo'lsin).
- `checker` (pyodide): `starter_code`, `tests` (assert kodlari, learner kodi
  bilan bir sessiyada bajariladi), ixtiyoriy `hints` (3 darajagacha ketma-ket ochiladi).
- `checker` (terminal): `files` (virtual FS deklaratsiyasi — papka/fayl
  qatorlari, qarang: `docs/scene-guide.md`), `expected_commands` (o'quvchi
  terishi shart bo'lgan buyruqlar), ixtiyoriy `hints`.

## Import

```bash
make import-labs   # content/labs dagi barcha lab.yaml larni yuklaydi
```

Yoki lokal venv bilan:

```bash
cd apps/api
python -m app.scripts.import_labs --labs-dir ../../content/labs
```

## Birinchi lablar

- `py-variables` — o'zgaruvchilar (pyodide, 2 qadam)
- `git-basics` — git init/add/commit (terminal, 2 qadam)
- `data-table` — sum/max (pyodide, 2 qadam)
