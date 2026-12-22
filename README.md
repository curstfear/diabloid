# Diabloid

Мрачная action-RPG для телефона, вдохновлённая Path of Exile 2. Работает прямо в браузере.

**Играть: https://curstfear.github.io/diabloid/**

![Бой в склепе](docs/combat.webp)
![Костяная роща](docs/grave.webp)

## Что внутри

- Три класса (воин, следопыт, чародей), у каждого девять умений. В бой берёте удар и ещё четыре.
- Умения качаете сами: 20 рангов, на 5-м и 12-м выбираете мутацию, которая меняет умение.
- Сила, ловкость, разум, стойкость: три очка за уровень.
- Камни поддержки: до четырёх в каждое умение.
- У врагов есть стойкость и слабость к стихиям, это видно до входа в зону.
- Добыча четырёх редкостей, уникальные вещи, сферы для улучшения.
- Дерево из 81 таланта.
- Три области, девять видов врагов и три босса: на глубинах 3, 6 и 9, дальше по кругу.
- Кровь, оторванные конечности, пыточные залы. Игра для взрослых.
- Бесконечный спуск: после каждой зоны выбираете путь, опасный даёт добычу лучше.

## Управление

На телефоне: левый палец водит героя, большая кнопка справа атакует. Умение можно нажать (само найдёт цель) или потянуть, чтобы прицелиться. Удобнее играть, повернув телефон горизонтально.

На компьютере: WASD, мышь, 1–4 умения, пробел перекат, Q и E фляги, F взаимодействие.

Прогресс хранится в браузере на этом устройстве.

## Сборка

Сайт статический, собранный `game.js` лежит в репозитории.

```
npm install
npm run build
```

Исходники в `src/`, скрипты подготовки моделей (`tools/models`), звука и иконок в `tools/`.

## Благодарности

- 3D-модели (все CC0): [Poly Haven](https://polyhaven.com), [Quaternius](https://quaternius.com) и авторы [OpenGameArt](https://opengameart.org): Paul Wortmann, City Building Game Art, EmoPreben, Rikindle3D, Lucian Pavel, sp3cim4n_, CDmir, StormKMD, AnyRPG, Olexanders
- Анимации: [KayKit, Kay Lousberg](https://kaylousberg.com) и Quaternius (CC0)
- Иконки: [game-icons.net](https://game-icons.net), Lorc, Delapouite и другие (CC BY 3.0)
- Музыка собрана из сэмплов [VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE) (CC0) и Sonatina Symphonic Orchestra, Mattias Westlund (CC Sampling Plus 1.0)
- Звуки: [free-sfx-library](https://github.com/Robj1925/free-sfx-library) и VSCO 2 CE (CC0), подробнее в `assets/sfx/LICENSE.txt`
- Шрифты: Forum, Alegreya SC, Alegreya Sans, Grenze Gotisch (SIL OFL)
- Движок: [three.js](https://threejs.org) (MIT)

Игра не связана с Grinding Gear Games и не использует материалы Path of Exile.
