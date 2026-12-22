# Сборка моделей

Скрипты превращают исходники CC0 в `assets/m/`. Нужны Python 3 и пакеты `bpy numpy scipy pillow pyfqmr`.

Порядок запуска:

1. `get.py ассет …` скачивает исходники в `a/` (зеркала zuujis-cc0; каталог лежит в `mir/plan`). Модели и анимации Quaternius лежат в `moor/`, клипы KayKit в `b/anims_kk.glb.gz`.
2. `jobs.py` и `jobs2.py` пишут задания `b/j*.json`; `ext.py b/jX.json` упрощает меши и переносит веса.
3. `chars.py` собирает персонажей, `anims.py` анимации, `props.py` окружение, оружие, мясо и оба атласа (запускать после `chars.py`), `ground.py` землю.
4. Из `b/` в `assets/m/`: `chars anims props gore` (.glb.gz), `atlas.webp` под именем `body.webp`, `env.webp`, `env_n.webp`, `g_*.webp`.

У всех персонажей общий скелет и одна длина ног, поэтому один набор анимаций подходит каждому. Развёртка с `u > 1.2` означает светящиеся глаза.
