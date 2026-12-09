> Исходники мода, инструменты и описание синхронизированы с `arena/68e37ffc-riftworld` (v0.39.5, коммит `e3cbaa2`). Исторические отчёты и изображения этой ветки (несколько гигабайт) остаются в исходной ветке и не копируются в `main`. Последующий коммит `4b07493` добавил только кадры и сборки, без изменений исходников.

# Мод «Разлом» — отчёт по доработкам (Рев 16.49)

Текущая версия: **0.58.0** (Minecraft Forge 1.20.1 / Java 17).

## Bedrock-порт (Riftworld для телефонов)

В репозитории есть порт на **Minecraft Bedrock**: поведение и ресурсы в одном `.mcaddon`, с настоящим
измерением Элисара на 1.26.50+ и legacy-сборкой для 1.21–1.26.4x.

* `dist/Riftworld-0.1.0.mcaddon` — современная сборка (Bedrock **1.26.50+**), измерение `riftworld:elisar`.
* `dist/Riftworld-0.1.0-legacy.mcaddon` — legacy-сборка (Bedrock **1.21–1.26.4x**), Элисар в Крае.

Установка на Android/iOS, таблица переноса, отличия и ограничения — в [BEDROCK.md](BEDROCK.md).
Исходники генератора — `bedrock/`. Порт проверен статически (сборка, ссылки, палитры структур, синтаксис
скриптов, схемы измерения/биомов), но не запускался в самой игре в этой среде.

## v0.58.0 — город живёт по распорядку, Маджа ожил

### Распорядок дня горожан

- **Днём** торговцы сидят за прилавками рынка лицом к покупателям, следят
  взглядом за игроком и зазывают: звук торговли и сердечки над прилавком.
  Подошёл покупатель — торговец встаёт его обслужить, отошёл — садится обратно.
- **Ночью** жители расходятся по ближайшим домам и спят (лежат на спине).
  Спящего можно разбудить: торговля и паника важнее сна.
- **Рано утром** жители идут к храмам и святыням (алтарный камень, идол,
  священные шесты) и молятся: руки скрещены, голова склонена.
- Окна времени: молитва 0–2000, рынок 2000–11000, сон 13000–23000. Между
  ними — свободные часы прогулок и работы.

### Стражи патрулируют парами

- Территории проверяются **по двое**: старший идёт по маршруту, ведомый
  держится сбоку-сзади и смотрит туда же. Пару видно в пробе `v58_guard_pair`.
- Отряды поселений теперь выставляют сразу **пару стражей** вместо одиночки.

### Эль Гран Маджа стал живым

- **Глубина гуляет**: крейсерские −32 блока ходят вверх-вниз на ±6 — зверь
  плывёт то ближе к свету, то вглубь (ноздри дифферента видно по корпусу).
- **«Хвост из воды»** раз в период: голова подходит к самой поверхности,
  хвост поднимается над морем на ~7 блоков с фонтаном брызг и всплеском.
- **Голова осматривается** по сторонам, **челюсть щёлкает** раз в ~24 секунды.
- Всё в пределах проверенных контуров столкновений: физика не тронута,
  окно хвоста не пересекается с выпрыгиванием.

### Проверки

- Новая CI-проба `tools/ci/folk_probe.sh`: ставит время суток и считает пары
  стражей, сидящих торговцев, спящих ночью и молящихся утром (`v58_guard_pair`,
  `v58_villager_state`).
- Проба океана следит за глубиной (подъём и спуск) и фазой хвоста
  (`v58_maja_state`: `breach` / `tail` / `targetY` / `jaw`).

### Скачать

- Мод: ++**[https://github.com/standimaoff-oss/riftworld/releases/download/v0.58.0/riftworld-0.58.0.jar](https://github.com/standimaoff-oss/riftworld/releases/download/v0.58.0/riftworld-0.58.0.jar)**++
- Dynamic Trees: ++**[https://github.com/standimaoff-oss/riftworld/releases/download/v0.58.0/riftworld-dt-0.58.0.jar](https://github.com/standimaoff-oss/riftworld/releases/download/v0.58.0/riftworld-dt-0.58.0.jar)**++

Контрольные суммы (SHA-256) — в `SHA256SUMS.txt` рядом с джобами.

## v0.57.0 — Морок и Мороковая Падь удалены, тюрьма тоже (история)

Три вещи вычеркнуты из мода целиком: хоррор-моб **Морок**, биом
**Мороковая Падь** и **тюрьма после смерти от стражей Элисара**.

### Морок удалён полностью

- тип сущности, яйцо призыва, дроп, спавн, рендерер, модель и geo, текстуры,
  записи в языках, креативная вкладка, конфиг атмосферы;
- всё, что его упоминало: `BoneRavenEntity` больше не уклоняется от «хозяев
  пади» — ворон снова пикирует сам.

### Мороковая Падь удалена полностью

- биом, регион генерации, выбор биома в `ElisarBiomeSource`, туман и небо
  в `ElisarSky`, деревья, укрытия, подлесок и вся отделка поверхности;
- **72 блока** пади: бледное дерево, гнилая роща, морозный терновник, мерзлота,
  пепельный мох, костяной колючник, ледяные клыки, туманный фонарь, морозный
  кирпич — вместе с моделями, текстурами, рецептами, таблицами добычи, тегами
  и переводами;
- гнилое дерево и терновые элементы из v0.56.0 ушли вместе с падью;
- **гнёзда рифт-кристалла** больше не привязаны к пади — теперь они
  встречаются в толще камня любых островов Элисара;
- **Смотритель Пращи остался в игре** и переехал в Пепельные земли: ставится
  на выжженную землю и только в темноте. Его трофей-уголёк переименован
  в «Уголёк Смотрителя Пращи» (`hollowwatcher_ember`).

### Тюрьма после смерти удалена

Раньше после смерти в розыске игрока **сажали в камеру** городской тюрьмы,
а его **вещи клали в сундук склада** рядом с ней. Теперь:

- игрока **не сажают** ни в камеру, ни куда-либо ещё — он возрождается как
  обычно;
- **вещи не конфискуются** и остаются при нём;
- склад при тюрьме не строится, камера не появляется;
- **розыск остался**: убийство, видимое городу, по-прежнему переводит стражей
  в погоню. Он живёт в `SavedData` и переживает перезапуск сервера.

Удалены: `world/ElisarJail.java`, состояния `jailCells` / `confiscated` /
`jailedOnce` в `world/ElisarLaw.java`, посадка в клетку, удержание в ней,
склад и конфискация в `world/ElisarLawEvents.java`.

### Попутно

- валидатор ассетов (`tools/rift/validate_block_assets.py`) проверяет теперь
  **273 блока / 563 модели** — все blockstate, модели, item-модели и текстуры
  на месте;
- шесть генераторов ассетов Пади (`tools/rift/gen_*morok*.py`) удалены;
- CI-проба закона (`tools/ci/elisar_law_probe.sh`) теперь проверяет, что игрок
  **не** посажен в тюрьму и **не** потерял вещи.

### Скачать

- Мод: ++**[https://github.com/standimaoff-oss/riftworld/releases/download/v0.57.0/riftworld-0.57.0.jar](https://github.com/standimaoff-oss/riftworld/releases/download/v0.57.0/riftworld-0.57.0.jar)**++
- Dynamic Trees: ++**[https://github.com/standimaoff-oss/riftworld/releases/download/v0.57.0/riftworld-dt-0.57.0.jar](https://github.com/standimaoff-oss/riftworld/releases/download/v0.57.0/riftworld-dt-0.57.0.jar)**++

Контрольные суммы (SHA-256) — в `SHA256SUMS.txt` рядом с джобами.

## v0.56.0 — гнилое дерево и терновые элементы Мороковой Пади

> ⚠️ Всё содержимое этого раздела (гнилое дерево, гнилая роща, морозный
> терновник и их блоки) **удалено в v0.57.0** вместе с Мороковой Падью.

Падь сгнила. Тёмная трухлявая древесина с мхом и костяной трухой — 15 новых
блоков, которые сразу читаются как «сгнившие», в отличие от бледного дерева.

### Что добавили

- **гнилое бревно** и **гнилая древесина**, обтёсанные варианты (кору снимается
  топором — работает `StrippablePillarBlock`, как и у бледного дерева);
- **гнилые** доски, ступени, плита, забор, калитка, дверь, люк,
  нажимная плита, кнопка;
- **терновая дверь** и **терновый люк** — гнилая древесина, заросшая колючками.

### Где это в мире

- **гнилые стволы** растут в пади отдельным видом: тёмное трухлявое дерево без
  кроны, у корня пень и мох;
- **заросшая засгона** — раз в ~285 колонок пади стоит сруб из гнилых брёвен
  с заколоченной дверью (гнилой или терновой) и колючками снаружи.

### Попутно починили

- **8 недостающих текстур.** У «гнилой рощи» (`rotwood`) и «морозного
  терновника» (`frostbriar`) не было текстур внутренности бревна —
  `rotwood_wood`, `rotwood_wood_top`, `stripped_rotwood_wood(+_top)`,
  `frostbriar_wood`, `frostbriar_wood_top`, `stripped_frostbriar_wood(+_top)`.
  Эти блоки показывались фиолетовым в мире и пустыми в инвентаре;
- **текстуры больше не «прыгают»**: генератор брал сид из `hash()`, а он
  рандомизируется при каждом запуске Python — теперь это sha1, и результат
  воспроизводим;
- **валидатор ассетов** (`tools/rift/validate_block_assets.py`) не знал про
  `strippableWood()` и пропускал целый класс блоков. Теперь проверяет
  **345 блоков / 741 модель** — все blockstate, модели, item-модели и текстуры
  на месте;
- торцы брёвен получили отдельную текстуру `_top`, а двери и люки —
  `render_type: cutout` (без него они рендерились непрозрачными).

### Скачать

- Мод: ++**[https://github.com/standimaoff-oss/riftworld/releases/download/v0.56.0/riftworld-0.56.0.jar](https://github.com/standimaoff-oss/riftworld/releases/download/v0.56.0/riftworld-0.56.0.jar)**++
- Dynamic Trees: ++**[https://github.com/standimaoff-oss/riftworld/releases/download/v0.56.0/riftworld-dt-0.56.0.jar](https://github.com/standimaoff-oss/riftworld/releases/download/v0.56.0/riftworld-dt-0.56.0.jar)**++

Контрольные суммы (SHA-256):

- `riftworld-0.56.0.jar` — `10223290043727ca74e09efe564f2c1375dce8d5a18ce470b21ff27f501e3928`
- `riftworld-dt-0.56.0.jar` — `ecd8632ce39bcf8fd654eb7dee12641d78692dca0120b140c13908e757d640aa`

## v0.54.0 — лица жителей, точные профессии и живая экономика Элисара

Рев 16.50: торговля перестала быть декорацией. Теперь у каждого жителя есть
**конкретная профессия**, он **и продаёт, и покупает**, а монеты добываются
**двухступенчатой переплавкой**, а не выдаются из воздуха.

### Нос у жителей больше не «упавший вниз»

Текстуры `elisar_villager.png`, `elisar_guard.png`, `elisar_archer.png`
перерисованы по **ванильной геометрии лица**:

- бровь — на строке 5, глаза — на строке 6 (ванильный villager: 13 и 14);
- **рот удалён** — из-за него морда читалась как «опрокинутая»;
- нос (снизу поднятый snout) покрашен в ванильные цвета:
  передняя грань `(144,94,67)`, боковая `(117,71,47)`;
- 3D-геометрия носа не трогалась: она и так совпадала с ванильной
  (`addBox(-1,-1,-6,2,4,2)`, смещение `(0,-2,0)`).

### Восемь точных профессий

`ElisarProfession`: **Каменщик, Кузнец, Оружейник, Травница, Рыбак, Пекарь,
Скульптор, Скупщик**. У каждой — своя профессиональная одежда (цвета плаща
и отделки), свой набор товаров и свой набор закупок. Имя жителя над головой
теперь локализовано (`profession.riftworld.*` — ru_ru и en_us).

### Торговля без падения экономики

- **каждый** торговец продаёт 6–7 позиций и **скупает 3** (всего 9–10 предложений);
- закупочная цена **всегда ниже** продажной — маржа не съедает капитал игрока;
- цены «плавают» в пределах ×0.25…×4 и **сохраняются в NBT** жителя, поэтому
  после перезагрузки мира они не сбрасываются;
- **нет арбитражей**: ни одна профессия не покупает то, что продаёт другая
  (проверяется `ElisarEconomy.noCrossProfessionCycle`, покрыто unit-тестами);
- `MerchantOffer` собран правильно: `costA` — что отдаёт игрок, `costB` — пусто,
  `result` — что получает игрок. Дукаты больше не лежат в `costB`.

### Монетная цепочка: руда → слиток → монета

```
ducat_ore / deepslate_ducat_ore
        │  переплавка (smelting / blasting)
        ▼
   ducat_ingot  («Монетный слиток»)
        │  переплавка (smelting / blasting)
        ▼
   elisar_ducat  («Городской червонец»)
```

- добавлен предмет `ducat_ingot` со своей моделью и иконкой 16×16;
- **прямого пути руда → монета больше нет** — рецепты-арбитражи
  `aurite_ingot_from_ducats` и `elisar_ducat_from_aurite_ingot` удалены;
- курс 1 слиток → 1 монета; блок `aurite_ore` перестал быть источником монет.

### Команды и проверки

- `/riftprofession` — сводка по профессиям и жителям;
- `/riftprofession <профессия>` — назначить профессию ближайшему жителю;
- `/riftstruct profession` — алиас сводки;
- `world/ElisarEconomy.java` вынесен в чистый helper, подключён unit-тест
  `tests/java/ElisarEconomyTest.java` (маржа, потолки, курс, циклы);
- живая проба на Forge-сервере проверяет цепочку слиток→монета, отсутствие
  короткого пути, наличие и продающих, и покупающих предложений.

## v0.53.0 — инструменты и прочая экипировка: тоже по ванильному принципу

Продолжение v0.52.0: то же, что было сделано с бронёй, теперь сделано с
инструментами, оружием, луком и щитами.

### Инструменты и оружие — ванильная геометрия, ванильная иконка

- 10 предметов (`aurite`/`riftcrystal` × меч/кирка/топор/лопата/мотыга) получили
  **ванильную модель** `parent: minecraft:item/handheld` с единственной плоской
  `layer0` — ровно как у ванильных `diamond_*` / `netherite_*`;
- **никаких самодельных 3D-моделей**: блок `elements` из моделей удалён
  полностью — именно из-за него инструменты выглядели «не ванильно»;
- иконки — **ванильного размера 16×16** (было 32×32 «chunky pixel-art»);
- текстуры — **настоящие ванильные силуэты**, перекрашенные в палитру мода
  с сохранением освещения граней: аурит = ванильный diamond (золото),
  рифт-кристалл = ванильный netherite (бирюза);
- палитры совпадают с бронёй: aurite hue 0.098 / sat 0.80,
  riftcrystal hue 0.445 / sat 0.74.

### Лук Элисара — ванильные состояния натяжения

Модель `elisar_bow.json` повторяет ванильный `item/bow.json`: `item/generated`,
ванильные ракурсы в руке и три `overrides` по предикату `pulling`/`pull`.
Текстуры `bow`, `bow_pulling_0..2` — ванильные, перекрашенные в палитру мода.
Натяжение тетивы работает без единой строки кода: клиент сам выбирает
состояние по предикату.

### Щиты — ванильная геометрия и свой рендерер

`elisar_shield` и `elisar_guard_shield` наследуют
`net.minecraft.world.item.ShieldItem`.

Выяснилось важное: в Forge 1.20.1 ванильный рендерер щита рисует **только**
предмет `minecraft:shield` (`BuiltinModelItemRenderer` → `stack.isOf(Items.SHIELD)`),
а ванильная модель `builtin/entity`/`item/shield` для кастомного щита не
работает — кастомный щит без собственного рендерера в руке просто пустой.
Именно поэтому в v0.48.0 и пришлось делать самодельные 3D-модели.

Теперь у мода свой рендерер, но с **ванильной геометрией**:

- `ShieldItemModel` — ровно ванильная геометрия щита: «plate» 12×22×1
  (UV 0,0) и «handle» 2×6×6 (UV 26,0) — те же кубы и те же UV-координаты,
  что у `ShieldEntityModel`;
- `ShieldItemRenderer` — `BlockEntityWithoutLevelRenderer`, который рисует щит
  текстурой `textures/entity/<имя>_base_nopattern.png` в палитре мода
  (аурит — золото, рифт-кристалл — бирюза), как это делают моды с
  кастомными щитами;
- модель предмета — плоская ванильная иконка `item/generated` 16×16
  плюс состояние `blocking`;
- `elisar_guard_sword` (меч стражи) — ванильный `handheld`, иконка 16×16.

### Убрано

- `v048_aurite_pal.png`, `v048_riftcrystal_pal.png`, `v048_guard_pal.png` —
  выдуманные «палитры» 64×64, которыми якобы текстурировались модели;
- `aurite_hammer` — осиротевшая текстура и модель предмета, который никогда
  не был зарегистрирован в `ModItems`.

### Как это сделано

Генератор `tools/rift/gen_v053_vanilla_tools.py` идемпотентен (повторный
запуск даёт byte-identical результат). Исходники ванильных ассетов 1.20.1
лежат в `tools/rift/vanilla_items/`, pristine-формы экипировки (щиты, меч
стражи) — в `tools/rift/gear_sources/`, поэтому генерация воспроизводима.
Старый генератор v0.48.0 (`gen_v048_weapons_and_tools.py`) помечен
DEPRECATED: он делал как раз те самодельные 3D-модели с выдуманными
палитрами, которых в моде больше нет.

Валидатор `tools/rift/validate_v048_armory_and_folk.py` теперь требует
ванильные `parent`, плоские `layer0` ровно 16×16, запрещает `elements`,
проверяет три состояния натяжения лука, `blocking`-override щитов и
наличие `entity/shield_base_nopattern` в пространстве имён мода.

### Кадры в игре

- ++**[https://github.com/standimaoff-oss/riftworld/releases/download/v0.53.0/frame-v053-items-dropped-tools.png](https://github.com/standimaoff-oss/riftworld/releases/download/v0.53.0/frame-v053-items-dropped-tools.png)**++ — все 14 предметов выложены на пол и сняты сверху
  (в репозитории: ++**[reports/ingame/0.53.0/frame-v053-items-dropped-tools.png](https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/ingame/0.53.0/frame-v053-items-dropped-tools.png)**++)
- ++**[https://github.com/standimaoff-oss/riftworld/releases/download/v0.53.0/frame-v053-tools-closeup.png](https://github.com/standimaoff-oss/riftworld/releases/download/v0.53.0/frame-v053-tools-closeup.png)**++ — витрина стойков с инструментами и оружием
  (в репозитории: ++**[reports/ingame/0.53.0/frame-v053-tools-closeup.png](https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/ingame/0.53.0/frame-v053-tools-closeup.png)**++)

## v0.52.0 — броня вернулась: ванильная геометрия и ванильные текстуры

### Главное: геометрия брони — ровно ванильная

Пользователь пожаловался, что старая броня мода была «сплошной без геометрии огромной».
Это была кастомная 3D-модель (`ElisarArmorModels`, 256×256 Box-UV с вложенными
костями) — она и выглядела неправильно.

Теперь брони **нет как кастомной модели вообще**:

- геометрия — штатный ванильный `HumanoidArmorLayer`
  (`ModelLayers.PLAYER_INNER_ARMOR` / `PLAYER_OUTER_ARMOR`), те же кубы, та же
  посадка на тело и та же UV-развёртка, что у ванильной брони;
- класс `ElisarArmorModels` и плоские атласы `aurite_armor.png` /
  `riftcrystal_armor.png` / `riftcrystal_armor_glow.png` **удалены**;
- материал — реализация `net.minecraft.world.item.ArmorMaterial`
  (`RiftArmorMaterials`), `getName()` возвращает `riftworld:<материал>`, и Forge
  1.20.1 сам находит текстуру по шаблону
  `<ns>:textures/models/armor/<материал>_layer_N.png` — ровно как у ванильной брони.

### Текстуры — по ванильному принципу

Ванильная броня красится двумя картами 64×32 в раскладке player-skin:
`<mat>_layer_1.png` (шлем, нагрудник, ботинки) и `<mat>_layer_2.png` (поножи).
Мы не рисуем их с нуля: берём настоящие ванильные атласы
(`diamond`, `netherite`, `leather` из `minecraft-assets` 1.20.1) и перекрашиваем
в палитры мода, **сохраняя попиксельное освещение граней** — тёмная грань остаётся
тёмной, блик остаётся бликом. Генератор: `tools/rift/gen_v052_vanilla_armor.py`.

Три комплекта:

| Комплект | Основа (ванильная) | Палитра | Защита (шлем/нагрудник/поножи/ботинки) |
|---|---|---|---|
| Кожаная | `leather_layer_1/2` | тёплая коричневая | 1 / 3 / 2 / 1 |
| Ауритовая | `netherite_layer_1/2` | золото-медь | 3 / 6 / 5 / 3 |
| Рифт-кристалл | `diamond_layer_1/2` | изумруд-бирюза | 3 / 8 / 6 / 3 |

Иконки предметов — 16×16, тоже перекрашены из ванильных
(`minecraft:item/generated`).

### Прочее

- 12 предметов брони (`leather_*`, `aurite_*`, `riftcrystal_*`), рецепты с
  **ванильными раскладками** (генератор `tools/rift/gen_v052_armor_recipes.py`).
  Раскладки — ровно ванильные 1.20.1 (`data/minecraft/recipes`): шлем `XXX`/`X X`,
  нагрудник `X X`/`XXX`/`XXX`, поножи `XXX`/`X X`/`X X`, ботинки `X X`/`X X`,
  ключ `X` + `category: equipment`;
- валидатор `tools/rift/validate_v048_armory_and_folk.py` переписан: он проверяет,
  что силуэт слоёв брони **побайтово совпадает с ванильным** (значит, геометрия
  действительно ванильная), что кастомных 3D-моделей брони нет, что материалы
  называются `riftworld:<mat>`, что текстуры `<mat>_layer_{1,2}.png` лежат 64×32
  ровно по тому пути, который собирает `HumanoidArmorLayer#getArmorLocation`,
  и что **в каждом shaped-рецепте мода все символы раскладки объявлены в `key`**
  (иначе Minecraft не грузит рецепт: «Pattern references symbol 'L' but it's not
  defined in the key» — именно из-за этого падали все серверные пробы CI).

### Имена методов `ArmorMaterial` — Mojmap, а не yarn

Forge 1.20.1 собран на **официальных маппингах Mojang**, поэтому интерфейс
`net.minecraft.world.item.ArmorMaterial` в 1.20.1 объявляет:

| Правильно (1.20.1) | Не существует |
|---|---|
| `getDurabilityForType(ArmorItem.Type)` | `getDurability(...)` |
| `getDefenseForType(ArmorItem.Type)` | `getProtection(...)` |
| `getEnchantmentValue()` | `getEnchantability()` |

С yarn-именами javac даёт «method does not override or implement a method from a
supertype», а с `getEnchantmentValue` в списке — ещё и «ModArmorMaterial is not
abstract and does not override abstract method».

### Редактор брони: режим «Слои»

Редактор (`tools/armor_editor`) умеет два режима:

- **«Иконки»** — 16×16, как раньше (`parts` в JSON);
- **«Слои»** — 64×32, настоящая карта брони в ванильной раскладке player-skin
  (`layers` в JSON: `layer_1` = шлем/нагрудник/ботинки, `layer_2` = поножи).

В режиме «Слои» 3D-превью показывает **ванильную геометрию брони** — те же кубы
из `PlayerModel.createMesh` (голова 8×8×8 с дилатацией 1.0, «шапка» с
дилатацией 0.5, тело, руки, ноги с зеркалированием левых), на которые наложена
нарисованная карта 64×32. То есть превью в редакторе — ровно то, что увидит
игрок. Генератор моделей превью: `tools/armor_editor/gen_vanilla_preview_model.py`.

Прямая ссылка на редактор v0.52.0:

- ++**[https://github.com/standimaoff-oss/riftworld/releases/download/v0.52.0/riftworld-armor-editor.html](https://github.com/standimaoff-oss/riftworld/releases/download/v0.52.0/riftworld-armor-editor.html)**++

### Броня в игре (настоящие кадры с Forge-сервера)

Снято вживую: манекен в полном комплекте рифт-кристалла на площадке
в поднебесном просторе, камера — штатный клиент Minecraft.

- ++**[https://github.com/standimaoff-oss/riftworld/releases/download/v0.52.0/frame-v052-armor-riftcrystal-front.png](https://github.com/standimaoff-oss/riftworld/releases/download/v0.52.0/frame-v052-armor-riftcrystal-front.png)**++ — спереди
- ++**[https://github.com/standimaoff-oss/riftworld/releases/download/v0.52.0/frame-v052-armor-riftcrystal-three-quarter.png](https://github.com/standimaoff-oss/riftworld/releases/download/v0.52.0/frame-v052-armor-riftcrystal-three-quarter.png)**++ — в три четверти
- ++**[https://github.com/standimaoff-oss/riftworld/releases/download/v0.52.0/frame-v052-armor-riftcrystal-side.png](https://github.com/standimaoff-oss/riftworld/releases/download/v0.52.0/frame-v052-armor-riftcrystal-side.png)**++ — сбоку

Витрина сделана серверной командой `riftstruct bb_armor_showcase`: она ставит
манекен в полном комплекте брони мода и печатает координаты камер.

## v0.51.0 — броня мода удалена, вместо неё редактор брони

### Редактор брони (сайт)

Одностраничный HTML, открывается где угодно — без сервера и без интернета:

- ++**[https://github.com/standimaoff-oss/riftworld/raw/arena/037a840e-riftworld/tools/armor_editor/riftworld-armor-editor.html](https://github.com/standimaoff-oss/riftworld/raw/arena/037a840e-riftworld/tools/armor_editor/riftworld-armor-editor.html)**++
- исходники сайта — ++**[https://github.com/standimaoff-oss/riftworld/tree/arena/037a840e-riftworld/tools/armor_editor](https://github.com/standimaoff-oss/riftworld/tree/arena/037a840e-riftworld/tools/armor_editor)**++

Что внутри:

- **три комплекта**: кожаная, незеритовая и алмазная броня — с ванильными
  иконками в качестве стартовой основы;
- **пиксельное рисование 16×16**: кисть, ластик, линия, прямоугольник, заливка,
  пипетка, зеркало по X, размер кисти 1–5 px, палитра и прозрачность;
- **3D-превью** — модель брони рисуется из настоящих коробок и реагирует на
  нарисованную текстуру, есть вращение;
- **экспорт JSON** — `pixels` (16×16 значений `#RRGGBBAA`, `0` = прозрачно),
  `parts` (шлем/нагрудник/поножи/ботинки) и `set` (leather/netherite/diamond).

Из этого JSON собирается настоящая броня мода: item-модели, текстуры,
слои брони, рецепты и лут.

Тесты: `node tools/armor_editor/test_pixels.js` — 20 проверок чистых
пиксельных операций. Сборка одностраничника: `python3 tools/armor_editor/build_single.py`.

### Что удалено в v0.51.0

- **Броня мода удалена целиком**: 8 предметов (аурит и рифт-кристалл × шлем,
  нагрудник, поножи, ботинки), классы `RiftArmorMaterials`, `ElisarArmorItem`,
  `ElisarArmorModels`, `RiftcrystalArmorGlowLayer`, item-модели, текстуры,
  рецепты, атласы `textures/models/armor/*`, генератор `gen_v049_hd_armors.py`,
  записи в языках, позиции в creative-вкладке, броня в снаряжении манекена
  и в награде профессии.
- Инструменты и оружие на тех же материалах (аурит, рифт-кристалл) остались.

## v0.50.0 — Костяной ворон вернулся, броня удлинена, деревья починены

### Смотреть картинки и файлы (GitHub)

**Кадры из игры (настоящий клиент Minecraft):**

- Костяной ворон — три четверти: ++**[https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/ingame/0.50.0/frame-bone-raven-three-quarter.png](https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/ingame/0.50.0/frame-bone-raven-three-quarter.png)**++
- Костяной ворон — сбоку: ++**[https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/ingame/0.50.0/frame-bone-raven-side.png](https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/ingame/0.50.0/frame-bone-raven-side.png)**++
- Костяной ворон — спереди, с раскрытыми крыльями: ++**[https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/ingame/0.50.0/frame-bone-raven-head.png](https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/ingame/0.50.0/frame-bone-raven-head.png)**++

**Релиз:** ++**[https://github.com/standimaoff-oss/riftworld/releases/tag/v0.50.0](https://github.com/standimaoff-oss/riftworld/releases/tag/v0.50.0)**++

### Что изменилось в v0.50.0

- **Костяной ворон вернулся в мод** (пользователь отменил его удаление): сущность
  `net.minecraft.world.entity.PathfinderMob` с управлением полётом, geo-модель
  `geo/bone_raven.json` (88 костей, 87 кубов) и собственный рендерер
  `BoneRavenRenderer`. В кадрах витрины птица читается целиком — чёрные крылья,
  костяной остов, клюв и горящий глаз.
- **Броня удлинена**: Aurite и Riftcrystal пересобраны в 2× HD — модели выше и
  вытянутее, текстуры 256×256, UV пересчитаны генератором
  `tools/rift/gen_v049_hd_armors.py`.
- **Деревья перекрашены**: листва Морока больше не чёрная — листья получили
  нормальный зелёный оттенок вместо почти чёрного силуэта.
- **Пегас и Вендиго по-прежнему удалены** (удаление не отменялось).

## v0.49.0 — 2× HD броня, объёмные предметы и всегда включённый Эль Гран Маджа

### Смотреть картинки и файлы (GitHub)

**Кадры из игры (настоящий клиент Minecraft):**

- Смотритель Пращи — хоррор-моб Пади Морока, три четверти: ++**[https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/ingame/0.49.0/frame-hollowwatcher-three-quarter.png](https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/ingame/0.49.0/frame-hollowwatcher-three-quarter.png)**++
- Смотритель Пращи — анфас: ++**[https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/ingame/0.49.0/frame-hollowwatcher-face.png](https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/ingame/0.49.0/frame-hollowwatcher-face.png)**++
- Бумажный дракон вдали (за пределами зоны симуляции): ++**[https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/ingame/0.49.0/frame-paper-dragon-far-a.png](https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/ingame/0.49.0/frame-paper-dragon-far-a.png)**++
- Эль Гран Маджа — корпус: ++**[https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/ingame/0.49.0/frame-maja-body.png](https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/ingame/0.49.0/frame-maja-body.png)**++
- Лиоплеуродон — голова: ++**[https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/ingame/0.49.0/frame-liopleurodon-head.png](https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/ingame/0.49.0/frame-liopleurodon-head.png)**++
- Броня Aurite и Riftcrystal вблизи: ++**[https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/ingame/0.49.0/frame-v049-armors-closeup.png](https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/ingame/0.49.0/frame-v049-armors-closeup.png)**++
- Инструменты и оружие (v0.53.0, ванильная геометрия): ++**[https://github.com/standimaoff-oss/riftworld/releases/download/v0.53.0/frame-v053-items-dropped-tools.png](https://github.com/standimaoff-oss/riftworld/releases/download/v0.53.0/frame-v053-items-dropped-tools.png)**++
- Рифткристал ночью: ++**[https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/ingame/0.49.0/frame-v049-riftcrystal-night-glow.png](https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/ingame/0.49.0/frame-v049-riftcrystal-night-glow.png)**++
- Жители Элисара: ++**[https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/ingame/0.49.0/frame-v049-elisar-folk.png](https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/ingame/0.49.0/frame-v049-elisar-folk.png)**++

**Концепт-референсы (AI):**

- Небесный скифф Элисара: ++**[https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/concept_refs_v049/01_elisar_sky_skiff_airship.png](https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/concept_refs_v049/01_elisar_sky_skiff_airship.png)**++
- Рифткристальный колосс-страж: ++**[https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/concept_refs_v049/02_riftcrystal_colossus_guardian.png](https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/concept_refs_v049/02_riftcrystal_colossus_guardian.png)**++
- Кузня Астральной Кузни: ++**[https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/concept_refs_v049/03_astral_forge_sanctum.png](https://github.com/standimaoff-oss/riftworld/blob/arena/037a840e-riftworld/reports/concept_refs_v049/03_astral_forge_sanctum.png)**++

**Файлы релиза:**

- Дерево релиза: ++**[https://github.com/standimaoff-oss/riftworld/tree/arena/037a840e-riftworld](https://github.com/standimaoff-oss/riftworld/tree/arena/037a840e-riftworld)**++
- Все кадры из игры: ++**[https://github.com/standimaoff-oss/riftworld/tree/arena/037a840e-riftworld/reports/ingame/0.49.0](https://github.com/standimaoff-oss/riftworld/tree/arena/037a840e-riftworld/reports/ingame/0.49.0)**++
- Концепт-листы: ++**[https://github.com/standimaoff-oss/riftworld/tree/arena/037a840e-riftworld/reports/concept_refs_v049](https://github.com/standimaoff-oss/riftworld/tree/arena/037a840e-riftworld/reports/concept_refs_v049)**++

### Концепт-референсы (AI)

Три выбранных концепт-листа лежат в `reports/concept_refs_v049/` (см. `README.md` там же):

- `01_elisar_sky_skiff_airship.png` — **вариант 2 из 2**: небесный скифф Элисара над облачным морем.
- `02_riftcrystal_colossus_guardian.png` — **вариант 1 из 2**: Рифткристальный колосс-страж с алебардой.
- `03_astral_forge_sanctum.png` — **вариант 2 из 2**: кузня Астральной Кузни под звёздным куполом.

### Броня: 2× HD и настоящие объёмные модели предметов

- **Надеваемая броня Aurite и Riftcrystal переведена на 2× HD**: атласы теперь 256×256
  (Box-UV без наложений), а геометрия вынесена во вложенную кость `"hd"` с масштабом
  0.5 юнита на тексель. Генератор: `tools/rift/gen_v049_hd_armors.py`.
- **Предметы брони теперь настоящие объёмные 3D-модели**, а не плоские спрайты:
  8 самостоятельных `models/item/*.json` (элементные модели) + 32×32-спрайты + палитры 64×64
  в `textures/item/v048_*_pal.png`. Генератор: `tools/rift/gen_v049_weapons_and_tools.py`.
- Светящийся слой Riftcrystal по-прежнему рендерится через `RenderType.eyes` — атлас 256×256
  работает «как есть».

### Оружие, инструменты, лук и щиты

- Перегенерированы в 3D с пятиступенчатой картой глубины: кирка, двусторонний топор, меч,
  лопата, лейка — в вариантах Aurite и Riftcrystal.
- **Рифт-лук с тремя стадиями натяжения** (`elisar_bow_pulling_0/1/2`) и **каплевидные щиты**
  (`elisar_shield`, `elisar_guard_shield`) плюс меч стража (`elisar_guard_sword`).
- Все модели — самостоятельные элементные модели с абсолютными UV в пикселях палитры 64×64.

### Эль Гран Маджа: редкое, но всегда включённое событие

- `allowIslandEating` теперь **по умолчанию `true`** (в `MajaConfig` и в аварийном откате).
- Маджа **выходит из воды** (`majaFeedStatus=breaching` во время подъёма) и:
  - **съедает небольшие острова целиком** (kind 2/3/4 при `R ≤ 28`: трава, голый камень
    `S_BARE` и каменный кант `S_COBBLE`);
  - **откусывает куски** у крупных органических островов (kind 1/2 при `R > 28`, только трава,
    радиус укуса 18).
- В естественную породу добавлены Dynamic Trees (`riftworlddt`: корни, стволы, ветви, листва),
  ванильная трава/земля/цветы и блоки Elisar (`COBBLE`, `COBBLE_SLAB`, `PATH`).
- Жёсткие предохранители (fail-closed): **одна** поставленная игроком блок-плитка,
  любой игрок рядом, незагруженные/старые чанки, блок-сущности и `mobGriefing=false`
  останавливают трапезу. `MajaSafetyPolicy.mayDevour(...)` теперь требует
  `placedBlocks == 0`.
- Длинная пауза между трапезами (`MEAL_COOLDOWN = 2400`) и редкий поиск (`SEARCH_INTERVAL = 80`).

### Городской закон Элисара: профессии, патрули и розыск

- **Профессии жителей** (`world/ElisarProfession.java`): восемь устойчивых ремёсел —
  кузнец, лекарь, плотник, ткач, рыбак, садовник, каменщик, торговец. Профессия
  выбирается по UUID жителя и не меняется при перезагрузке мира; у жителя своя
  одежда и свои торговые товары.
- **Патрули по дорогам и мостам** (`world/PatrolRoute.java`): стражи идут по
  настоящим сегментам `CityPlan` — дорогам, мостам и площадям — а не бродят
  наугад (`tools/ci` снимает это в игре).
- **Ответный удар и предупреждение**: удар по стражу больше не проходит без
  последствий — страж отвечает (не убивая), выносит предупреждение со счётом
  1..3 и поднимает тревогу.
- **Розыск**: убийство жителя или стража, **видимое городу**, ставит убийцу в
  розыск — стражи переходят в погоню
  (`world/ElisarLawEvents.java`, `world/ElisarLaw.java`).
  Розыск — это `SavedData`, поэтому переживает перезапуск сервера: обойти
  наказание перезаходом в игру нельзя.
- **Тюрьма и склад**: в v0.49.0 после смерти разыскиваемого сажали в камеру
  городской тюрьмы, а его вещи клали в **сундук на складе** рядом с ней.
  *(Удалено в v0.57.0: тюрьмы больше нет — после смерти игрок возрождается
  как обычно, вещи остаются при нём, розыск не снимается.)*

### Перестройка Мороковой Пади: свои деревья и новый хоррор-моб

> ⚠️ Раздел исторический: **Мороковая Падь и Смотритель Пращи удалены в
> v0.57.0**. Смотритель Пращи остался в игре, но живёт теперь в Пепельных
> землях, а гнилая роща и морозный терновник ушли вместе с падью.

- **Своя древесина вместо перекрашенной ванильной.** Гнилая роща (чёрное
  узловатое дерево с плотной тёмной кроной) и Морозный терновник (скрученное
  колючее дерево с ледяной листвой). Полные наборы блоков: брёвна, обтёсанные
  брёвна, дерево, доски, ступени, плита, забор, ворота, дверь, люк, плита
  давления, кнопка, листва, росток — с текстурами 16×16, блок-стейтами,
  моделями, лут-таблицами, рецептами и обоими языками.
  Генератор: `tools/rift/gen_v049_morok_woods.py`.
- **Лес втрое плотнее и темнее**: сетка деревьев 5×5 → 3×3, вероятность
  постановки 0.62 → 0.88, кроны смыкаются в сплошной тёмный полог; сухостой
  теперь из чёрной гнилой древесины.
- **Новый моб — Смотритель Пращи** (`riftworld:hollowwatcher`): 3.4 блока ростом,
  худой, с костяной головой-фонарём и двумя ледяными щелями-глазами, которые
  светятся в темноте. Он **стоит неподвижно, пока на него смотрят**, и рвётся
  на жертву в тот миг, когда взгляд отведён. Удар замедляет и ослепляет,
  горит не боится, спавнится редко (2% днём, 18% ночью, не больше одного на
  игрока). Своя geo-модель, светящиеся глаза, рендерер, яйцо призыва и спавнер
  биома. Генератор: `tools/rift/gen_v049_hollowwatcher_model.py`.

### Удалённые и исправленные существа

- **Пегас и Вендиго удалены полностью**: типы сущностей, яйца призыва, дроп,
  спавн, рендереры, модели, geo, текстуры и записи в языках.
- **Костяной ворон удалён**: его полёт выглядел странно — сущность, модель, geo,
  текстуры, яйцо, дроп (костяное маховое перо) и все ссылки в CI.
  *(Удаление отменено в v0.50.0: ворон вернулся вместе со своим geo, текстурой,
  яйцом призыва и дропом — см. раздел v0.50.0 выше.)*
- **Кальмар стал больше**: хитбокс 0.85×1.15 → 1.30×1.75, масштаб рендера
  0.55 → 0.86.
- **Морской змей**: стал немного крупнее, хвост двигается **напрямую** (вверх-вниз),
  а не виляет вбок, повороты стали плавнее — скорость поворота падает с
  величиной ошибки курса.
- **Лягушка**: шаговая анимация вращала корневые коробки ног, и ноги улетали от
  тела — теперь сгибаются настоящие суставы (бедро, голень, верхняя и передняя
  часть), тело подпрыгивает и наклоняется в шаг, а амплитуда читается издалека.
- **Эль Гран Маджа** (титан длиной 322 блока) больше не крутится: предел скорости
  поворота 0.85 → 0.32 рад/тик, курс меняется редко и по широкой дуге, крейсер
  8.4 → 12 блоков в секунду.
- **Бумажный дракон летает на дальней дистанции**: `clientTrackingRange` был
  32 блока, клиент переставал получать позицию, позвоночник замирал, и дракон
  «рисовался, но не двигался». Теперь 128; радиус трекинга поднят до 64 и у всех
  остальных существ мода (было 8–14).

### Яйца призыва и текстуры предметов

- **Все 41 яйцо призыва — в ванильном стиле**: `item/generated` + собственная
  текстура 16×16 по фирменному рецепту Minecraft (серое крапчатое яйцо +
  цветное пятно из маски `spawn_egg_overlay.png`).
- **Большинство текстур предметов — настоящая ванильная графика**, перекрашенная
  по яркости в цвета мода, а не нарисованная в чужом стиле
  (`tools/rift/gen_v049_item_textures.py`, источник — ассеты Minecraft 1.20.1).
- **Ведро элисарской воды** — обычная ванильная текстура ведра в другом цвете
  (синее); ведро морского конька — та же форма в оранжевом.
- **Riftcrystal — изумрудная текстура**: ванильный изумруд, перекрашенный в
  ярко-зелёный, вместо малинового пятна.

### Модели рыб

Все 11 видов пересобраны с настоящей анатомией: жаберные крышки с щелью,
ободок пасти, лучи на спинном, хвостовом и грудных плавниках, светлая полоса
чешуй на животе, крестец между головой и телом, выпуклый глаз с белком и
зрачком, второй спинной и анальный плавники, рёбра панциря и когти у черепахи,
бахрома по краю колокола медузы, бронированная морда у удильщика и глумнорыба.
Атлас вырос с 64×64 до 128×128; всего по рыбам 411 коробок вместо 262.
Генератор: `tools/rift/gen_v049_fish_models.py`.

### Тесты и CI

- `tools/rift/validate_v048_armory_and_folk.py` переписан под v0.49.0: атлас 256×256,
  абсолютные UV 0–64 в моделях предметов, диапазон яркости glow 0.20–0.55,
  проверка новых правил Маджа.
- `tools/ci/maja_feeding_probe.sh` принимает промежуточный статус `breaching` и дополнительно
  проверяет, что **одна** плитка игрока прерывает трапезу.
- Джоб `maja-feeding` в `.github/workflows/sea-check.yml` теперь запускается и на
  `arena/037a840e-riftworld`.
- **`tools/rift/validate_v049_synched_data.py`** — ловит мобы, которые падают
  с `NullPointerException` прямо в конструкторе: `EntityDataAccessor` нужно не
  только объявить через `defineId()`, но и зарегистрировать через
  `entityData.define()`. Именно так в v0.49.0 сломался страж Элисара — он вообще
  не появлялся в игре, а значит, не было ни патрулей, ни розыска, ни тюрьмы.
- Джоб `elisar-law` проверяет вживую **всю цепочку закона**: патруль стража по
  дороге, предупреждение без убийства, убийство стража при свидетелях → розыск →
  смерть → клетка → вещи в сундуке склада рядом с тюрьмой.
- Пробы теперь не превращают исключение в безликое «An unexpected error
  occurred»: `riftstruct` печатает класс ошибки, сообщение и кадры стека.
- **`tools/rift/validate_v049_frames.py`** — проверяет, что в каждом кадре из игры
  виден объект, а не пустое небо. Кадры «дальнего» бумажного дракона раньше были
  чистым градиентом, и это было видно только глазами.
- Проверка кадров вынесена в отдельную джобу `frames-quality`: раньше плохой кадр
  ронял сборку `jar`, а без `jar` нечем снять новый кадр — получался замкнутый круг.
- **Кадры наконец показывают мобов.** Витрина Смотрителя Пращи искала сушу Пади в
  измерении Элисара (проба зовётся как `execute in riftworld:elisar run riftstruct …`),
  где суши Морока нет вовсе: камера уезжала в пустоту, и кадр был ночным небом.
  Теперь проба берёт настоящий обычный мир.
- «Дальние» кадры дракона снимаются по его **настоящей** позиции: дракон летит,
  и камера, поставленная вслепую в точку спавна, промахивалась мимо.
- Бумажный дракон рисуется процедурно и печатает в лог клиента собственный
  отпечаток. Раньше CI ждал строку `[riftworld] geo paper_dragon:`, которой
  дракон не печатал никогда (он не пользуется `GeoModel`) — проверка была
  непроходимой by design.
- Проба городского закона говорит с нужным измерением: RCON исполняет команды в
  обычном мире, а стражей проба ставит в Элисаре. Команды `kill`/`damage` били
  несуществующую цель, поэтому и «стражей не удалось заспавнить», и вся цепочка
  закона (розыск → тюрьма → сундук) рвалась. Отчёт пробы дополнительно пишется
  прямо в `reports/ci_diag/elisar-law__probe.txt`.

---

# Мод «Разлом» — отчёт по доработкам (Рев 15.4)

Текущая версия: **0.45.4** (Minecraft Forge 1.20.1 / Java 17).
Скачать: **[release v0.45.1](https://github.com/standimaoff-oss/riftworld/releases/tag/v0.45.1)** —
`riftworld-0.45.4.jar` ставится в `mods` вместо предыдущего Riftworld,
`riftworld-dt-0.45.4.jar` — необязательный аддон к Dynamic Trees (нужен сам DT).
В том же релизе и в `reports/ingame/<версия>/` лежат **кадры из игры**: `frame-*.png` (настоящий клиент Minecraft,
одна сессия, суперплоский тестовый мир и сгенерированный океан Элисара).
Перед обновлением сделайте резервную копию мира.

## v0.45.4 — кадры вблизи

- Камера для кадров пегаса подведена на 2–4 блока (телеобъектив), лиоплевродона — на 3 блока
  от морды, Maja снимается с ~150 блоков, чтобы оставаться в пределах прорисовки.
- Сами модели и ассеты в этой версии не менялись: только ракурсы съёмки.

## v0.45.3 — пегас лошадиного размера

- Оснастка пегаса рендерится в масштабе **0.48** вместо 0.66: конь стал 2.0 блока в холке и
  ~3 блока в длину (раньше был почти втрое крупнее настоящего), седло и посадка всадника
  пересчитаны под новый масштаб (`getPassengersRidingOffset = 1.22`).
- Шея пегаса перестроена: длинная арка от холки вперёд, голова вынесена вперёд и вверх,
  грива — низкий гребень по хребту шеи, без шипов над головой.
- Кадры из игры теперь снимаются с телеобъективом с 4–6 блоков; Maja снимается в пределах
  прорисовки, чтобы её было видно, а не оставалась за спиной дальности.

## v0.45.2 — контраст текстур и кадры из игры с нормальной рамкой

- Шкура пегаса получила заметный контраст: верхние грани светлые, бока на два тона темнее,
  низ почти серый — на скриншотах из игры силуэт больше не сливается в белое пятно.
- Скрипт кадров переснят с телеобъективом (FOV 20°) и с камеры в 5–9 блоках от моба;
  Maja снимается в плоском тестовом мире, где её видно целиком и вблизи головы.

## v0.45.1 — детализация текстур и исправления Maja

- **Текстуры фауны переписаны**: раньше поверх процедурного рисунка шкал и шерсти
  накладывался ровный градиент, который заливал каждый кубоид одним цветом — отсюда «сплошные
  квадраты» в игре. Теперь порядок обратный: сначала база с градиентом, затем рисунок
  (ряды чешуек с тёмным швом и подсвеченным гребнем, направленные пряди шерсти, бородки перьев),
  затем фаска в один тексель по краю каждой грани и легкий тон-вариант на повторяющихся деталях.
- **El Gran Maja**: закрыты **две дыры позади головы** (задняя стенка затылка сплошная,
  изнутри), из пасти убрана **перекладина** — внутренняя сагиттальная стенка, которая
  читалась как планка между зубами. Число кубоидов: 3570.
- **Кадры из игры** вместо софтверных превью: отдельный прогон CI поднимает Forge-сервер,
  запускает настоящий клиент под Xvfb и снимает пегаса, лиоплевродона и Maja.

## v0.45.0 — новая фауна, гладкая голова Maja, чистые мосты

- **Пегас и лиоплевродон пересобраны заново** по ИИ-референсам
  ([пегас в профиль](reports/reference_fauna/refs_v2/pegasus_ref_ai_01.png),
  [пегас в полёте](reports/reference_fauna/refs_v2/pegasus_ref_ai_02.png),
  [лиоплевродон в профиль](reports/reference_fauna/refs_v2/liopleurodon_ref_ai_01.png),
  [лиоплевродон в три четверти](reports/reference_fauna/refs_v2/liopleurodon_ref_ai_02.png)).
  Новые оснастки: пегас — 27 костей / 422 кубоида / атлас 512, лиоплевродон — 16 костей /
  513 кубоидов / атлас 1024. Корпус, шея и хвост собраны трубчатыми секциями с фаской, поэтому
  силуэт читается как тело, а не как стопка плашек; у лиоплевродона новая крокодилья морда
  с бровями, ноздрями, губной полосой и двумя рядами зубов в шахматном порядке, нижняя челюсть —
  отдельная анимируемая кость.
- **Новые клиентские анимации** (0 пакетов): у пегаса диагональная рысь с подгибанием бабок,
  покачивание корпуса, кивок шеи, трепет гривы и хвоста, редкое подёргивание ушей, подъём крыльев
  в покое и полный взмах в полёте с запаздыванием кисти; у лиоплевродона бегущая волна по телу
  и хвосту, гребля четырьмя ластами с опережением передней пары, противо-качание головы и
  приоткрывание пасти на укусе.
- **El Gran Maja**: голова сглажена (26 слоёв, узкие полосы, глаза утоплены и стали плоскими
  тёмными бусинами вместо выступающих кубов), скорость выросла до 0.42 блока/тик с множителем
  сложности, повороты стали плавными (до ±0.85°/тик, до ±96° за 300–600 тиков) и сопровождаются
  креном корпуса и наклоном носа.
- **Из мостов убрана ритуальная мозаика**: настил виадуков — каменный пол и аслар, замковый
  камень — позолота; блоки мозаики в городе остались только в храмах.
- **Сундук городского храма больше не пуст**: добавлена таблица `chests/elisar_temple.json`
  с **1–3 камнями резонанса** (равномерный `set_count`) и обычным пулом добычи.

Превью новой модели (софтверный рендер той же геометрии, что уходит в игру, без текстурных
эффектов игры): [пегас, крылья подняты](reports/reference_fauna/pegasus_preview_folded.png),
[пегас, профиль](reports/reference_fauna/pegasus_preview_side.png),
[пегас, взмах](reports/reference_fauna/pegasus_preview_flight.png),
[лиоплевродон, профиль](reports/reference_fauna/liopleurodon_preview_side.png),
[лиоплевродон, вплавь](reports/reference_fauna/liopleurodon_preview_swim.png),
[лиоплевродон, в лоб](reports/reference_fauna/liopleurodon_preview_front.png).
Это превью геометрии, а не скриншоты из игры.

## v0.44.3 — глубокий океан Maja

В новых чанках открытого ядра океана 120 блоков воды; Maja обычно плывёт под поверхностью, не расходуя воздух в воде Элисара. Добавлены вариация ритма плавания, пузырьки и улучшенная видимость. Существующие чанки не перегенерируются. [Проверки Forge и клиента](https://github.com/standimaoff-oss/riftworld/actions/runs/42040104155); [план и ограничения](PLAN.md). Снимки из сгенерированного океана постановочные и тёмные; визуальное качество требует дальнейшей оценки в игре.

## v0.43.1 — El Gran Maja

- Усилена волна плавания, добавлены периодический подъём из воды и брызги при пересечении
  поверхности, а при поглощении — движение челюсти. Сервер проверил подъём примерно на 20 блоков.
  Это подъём всего тела без наклона и баллистической траектории; он может прерываться при
  препятствиях или незагруженных чанках. Кадры `reports/check-0.43.1/maja-breach-*.png` сняты
  в искусственной тестовой сцене с водой, а не в естественном океане.
- Экспериментальное поедание по-прежнему **выключено по умолчанию**. Только на копии мира его
  можно включить через `allowIslandEating = true` в `config/riftworld-maja.toml` с перезапуском.
  Один настоящий средний остров (R=23.38) на отдельном сервере был успешно обработан: удалено
  28207 натуральных блоков; при выключенном mobGriefing за 124 активных тика не удалено ни одного.
  В тесте Maja был установлен вручную и чанки принудительно загружены; это не доказывает, что он
  сам найдёт подходящий остров в любом мире. Защиты не обходились: близкий игрок, незагруженные
  или неизвестные чанки, пять зафиксированных блоков, неизвестные материалы и блок-сущности
  прерывают операцию. Команды и другие моды могут изменять мир без отслеживаемых событий —
  полной безопасности сохранений гарантировать нельзя.
- Естественный спавн в новом океане, серверные столкновения и граница мира, клиент и запуск с
  Dynamic Trees проверены в [CI](https://github.com/standimaoff-oss/riftworld/actions/runs/42028111298).
  Диагностика: `/riftmajapose`, `/riftmajaisland`, `/riftmajacheck` (операторские команды).

## v0.42.2 — кораблекрушение в новом океане

- Корпус прототипа корабля переработан: асимметричный силуэт, неровный разлом,
  тёмная нижняя обшивка, участки гнили, ограждения, наклонная мачта и обломки.
  Он пока без интерьера и добычи; при пересечении с твёрдым рельефом части не ставятся.
- Корабль генерируется лишь в новых чанках, вне открытого ядра Maja; первый ориентир
  в Элисаре — `2315 62 2126`. Уже сгенерированные чанки не изменяются.
- Настоящий Forge-клиент сфотографировал [общий вид](reports/check-0.42.2/ocean-wreck-overview.png)
  и [другой ракурс](reports/check-0.42.2/ocean-wreck-bow.png). Есть также новые кадры
  [пегаса](reports/check-0.42.2/fauna-pegasus-unsaddled.png) и
  [лиоплевродона](reports/check-0.42.2/fauna-liopleurodon.png); модели в этом обновлении не менялись.
- Сборка, генерация корпуса и мачты, естественный спавн Maja, атака лиоплевродона,
  клиент, столкновения и запуск с аддоном прошли [CI](https://github.com/standimaoff-oss/riftworld/actions/runs/42014718503).

## v0.42.0 — новые модели и прототип корабля

- Геометрия и текстуры пегаса и лиоплевродона пересозданы по прежним референсам; исходник
  `tools/rift/build_fauna_v2.py`, редактируемые модели — в `reports/reference_fauna/`.
  Сохранены независимые суставы, анимация и отображение седла. Кадры настоящего клиента:
  `reports/check-0.42.0/fauna-*.png`. Это пока не подтверждение точного совпадения с референсами;
  в игре желательно отдельно проверить модели крупным планом и посадку игрока.
- Начат разбитый парусник: два фрагмента корпуса, палуба и мачта. Это **первый прототип**,
  без добычи и интерьера. Он генерируется за пределами свободного ядра Maja только в новых
  чанках; твёрдые блоки не заменяются, поэтому при пересечении с островом корабль может
  получиться неполным. В регионе (0,0) ориентир — Элисар `2315 62 2126`.
- Реальный сервер проверил два блока корпуса и мачты в новых чанках, естественный спавн Maja,
  атаку лиоплевродона и столкновения; также прошли сборка, запуск клиента и аддона Dynamic Trees
  ([CI](https://github.com/standimaoff-oss/riftworld/actions/runs/41983008564)). Полный
  внешний вид корабля в клиенте пока не проверен.

## v0.41.4 — проверенная сборка

- Исправлены повторные вычисления генератора и другие горячие участки. В одном прогоне Forge
  36 чанков в новом океанском регионе достигли состояния FULL с коренной породой за 4 с против
  34 с у 0.40.0. Новая версия генерирует в этой области открытое океанское ядро вместо части
  островов, поэтому это не сопоставление одинакового рельефа и не гарантия ускорения всех миров,
  FPS или загрузки сущностей. Отчёты: `reports/check-0.41.4/performance.txt` и
  `reports/performance/released-0.40.0-ready.txt`.
- Переработаны модели и движение лиоплевродона и пегаса, добавлены ресурсы существующих трофеев.
  Кадры клиента в `reports/check-0.41.4/` показывают разные положения плавников и крыльев;
  точное визуальное сходство с референсами остаётся вопросом пользовательской оценки.
  Посадка игрока на пегаса отдельно не проверена.
- В новом океанском регионе наблюдался естественный спавн El Gran Maja, а лиоплевродон
  атаковал игрока в серверном тесте. Maja по-прежнему требует полностью загруженных чанков,
  свободного пространства и соблюдения границы мира; рекомендуется `view-distance=12` или выше.
  Старые чанки не перегенерируются, поэтому уже созданные острова могут мешать спавну;
  новый мир даёт наиболее надёжную проверку. Поедание островов выключено по умолчанию.
- Сборка, сервер, клиент, дроп, проверка столкновений и запуск с Dynamic Trees прошли в
  [CI 0.41.4](https://github.com/standimaoff-oss/riftworld/actions/runs/41885044228).
  [Профиль 0.40.0](https://github.com/standimaoff-oss/riftworld/actions/runs/41885044397).

## v0.41.1 — экспериментальные исправления

- Кэшируются в том числе отсутствующие регионы MistKeep и MorokHollow; раньше они многократно
  пересчитывались при генерации. В одном диагностическом прогоне команда загрузки региона заняла
  5 с против 35 с в 0.41.0, но это не измерение времени полной генерации всех чанков и не гарантия FPS.
- Лиоплевродон распознаёт игрока в жидкости Элисара и не игнорирует его из-за дневного света.
  Увеличены ласты и размах хвоста, пегасу расширены крылья и усилены взмахи. Охота и сходство с
  референсами требуют дополнительной проверки непосредственно в игре.
- Maja пробует несколько высот с теми же проверками блоков, границы и загруженных чанков.
  **Естественный спавн в новом тестовом океане за две минуты не наблюдался**, поэтому проблема не
  считается решённой. При недостаточной дальности загрузки он по-прежнему не может появиться безопасно.
- Forge-сборка, проверка столкновений, дропа, запуска аддона и загрузки моделей клиентом прошли.
  Это не полноценное испытание поведения и анимаций в живом мире; делайте резервную копию сохранения.

## v0.41.0 — существа, трофеи и оптимизация Элисара

- Лиоплевродон и пегас полностью пересобраны по предоставленным референсам: новые текстуры,
  отдельные суставы, плавники и челюсть у морского ящера, ноги и крылья у пегаса. Седло
  отображается только после установки; высота посадки скорректирована под новую модель.
- Для зарегистрированных трофеев `wendigo_antler` и `pegasus_feather` добавлены текстуры и модели,
  обновлён зуб лиоплевродона. Добавлены недостающие модели яиц призыва этих существ.
- Генерация шума вынесена из последовательной очереди, повторные вычисления пещер сгруппированы
  по колонкам; проверка Maja не загружает дополнительные чанки и не пропускает твёрдые блоки в воде.
  Лишняя многократная отрисовка дочерних костей GeoModel удалена. Фактический эффект зависит от машины и мира.
- Для естественного появления Maja должны быть уже загружены **все** чанки по длине существа.
  На сервере рекомендуется `view-distance=12` или больше; при меньшей дальности спавн может не состояться.
  Ради этого мод не принудительно загружает территорию; в старом мире сохранён прежний учёт спавна.
- CI 0.41.0 собрал оба jar и проверил Forge-сервер, дроп трёх трофеев, столкновения Maja, запуск
  с Dynamic Trees и загрузку моделей клиентом. Снимки существ в `reports/reference_fauna/client/`
  получились слишком дальними для оценки деталей и седла; посадка игрока на пегаса отдельно не проверена.
  Сравнение колонок и столкновений выполнялось локально с упрощёнными заглушками, а отдельный стресс-тест
  гонок кэша в Forge не завершён. Профили в `reports/performance/` диагностические: завершение всей
  генерации чанков и FPS не измерялись, количественное ускорение пока не доказано.

## v0.40.0 — El Gran Maja и его океан

- В Элисар добавлен редкий океан `riftworld:maja_ocean`: пятна примерно через 4096 блоков, более глубокое дно
  и лишь немного отличающийся оттенок воды. Один постоянный естественный спавн Maja допускается на океанский регион.
- Модель около 322 × 116 блоков с атласом 4096², изогнутыми разными зубами, глазами под бровями,
  подвижной челюстью и волной вдоль хвоста. Существо не преследует игроков; иногда поднимается над водой.
- Движение останавливается, если консервативные объёмы анимированных частей встречают твёрдые блоки,
  границу мира или незагруженные чанки; при неожиданном попадании блока внутрь модель временно скрывается.
  Из-за масштаба существа потребуется достаточная дальность загрузки чанков.
- Экспериментальное поедание **выключено по умолчанию**: проверка разрушения в игре ещё не завершена.
  Для испытаний на копии мира можно включить `allowIslandEating = true` в `config/riftworld-maja.toml`
  и перезапустить сервер/мир. Поедание ограничено небольшими и средними дикими островами в этом океане;
  оно поэтапно работает **только** в полностью загруженных новых чанках с журналом, при отсутствии игроков
  рядом, менее пяти записанных поставленных блоках и разрешённом `mobGriefing`. Записанные блоки и
  соседние опоры сохраняются; неизвестные материалы, block entity и запреты Forge останавливают работу.
  Поршни и некоторые команды редактирования дополнительно делают область недоверенной. Журнал не может
  гарантировать отслеживание каждого изменения сторонними модами: перед обновлением сохраняйте резервную копию мира.
- Старые загруженные чанки не перегенерируются и считаются недоверенными для разрушения. В сохранённых
  мирах без настройки нового биома он может не появиться; для гарантированной генерации нужен новый мир.
- [Модель и сравнения с референсом](reports/el_gran_maja_model/README.md); [три ИИ-концепта
  океанских структур](reports/el_gran_maja_refs/README.md) — это эскизы, а не добавленные в игру постройки.

## v0.39.5 — кадры моделей снимаются первыми; если сервер падает, это видно в логе

Прогон #384 (v0.39.4) оборвался на кадре 127: клиент умер на «Хрустальных разломах», после чего
**все** пробы возвращали пустоту, а кадры 128…152 не снялись вовсе. Кадры Пегаса и Вендиго стояли
в самом конце очереди — то есть новые модели никто не увидел именно из-за места в списке.

- Блоки `v34_pegasus`, `v35_wendigo`, `v36_morok_biome` перенесены **до** генерации архипелага
  Хрустальных разломов: кадры новых моделей снимаются, даже если поздняя часть прогона упадёт.
- `RCON()` теперь пишет в лог клиента явный маркер `!! RCON не отвечает — сервер или клиент умер
  посреди прогона`, поэтому обрыв больше не выглядит как «моб не заспавнился».
- В `reports/iteration-N/` публикуются `server_latest.log`, `server_console.log` и `crash/*.txt`:
  в #384 лога сервера не было вообще, и причину смерти клиента было не установить.

## v0.39.4 — Падь стояла на кромке острова: лес был редким не из-за решётки

Разбор `trees=2` из прогонов #378–#382: дело было не в плотности деревьев, а в том, **где стояла проба**.
- `MorokHollow.landSpot` возвращал первую «сухую» точку, а в отчёте было видно `above=2` — то есть из
  9 кандидатов над водой торчали всего два, всё остальное вокруг — океан. Деревья растут только на
  островах, поэтому в радиусе 32 блоков их и было два.
- Теперь точка выбирается по **площади суши**: перебирается пятно 5×5 по 16 блоков, для каждой сухой
  точки считается, сколько из 8 направлений на 20 блоках — тоже суша, и берётся самая «лесная»
  (нужно ≥ 6 из 9). В отчёт добавлено `land_ring=`.
- Регион Пади теперь требует **≥ 50 % суши** по кольцам (было 25 %): биом больше не садится на
  крошечный островок или кромку.
- Проба считает стволы в том же расширенном окне высот, что и блоки (`ground-22 … ground+28`):
  лес на склонах ниже точки пробы раньше просто не попадал в счёт.

## v0.39.3 — почему Пегас и Вендиго выглядели «кучей плит»: они стояли на голове

По замечанию: «очень плохие модели и текстуры у тех мобов». Причина оказалась не в детализации,
а в **системе координат**: в Minecraft ось **Y модели смотрит вниз**, а вся геометрия писалась «вверх»
(0 = земля под лапами). Итог: в игре Пегас и Вендиго появлялись **перевёрнутыми** — ноги в небе,
голова в земле, — и на кадрах это читалось как бесформенная куча плит.

- `Rig.write(..., flip_y=True)` — зеркалит Y у кубоидов и пивотов, поэтому модели можно по-прежнему
  писать «вверх». Применено к **Пегасу**, **Вендиго** и **Мороку** (он был собран так же).
- **Пегас переделан**: был 6.1 блока в ширину при 1.75 в высоту (крылья торчали в стороны). Теперь
  холка 2.5 блока, корпус 2.1×3.6, **крылья сложены вдоль корпуса** тремя ярусами маховых, ноги с
  копытами, грива, хвост и седло с золотой отделкой. 54 кубоида.
- **Вендиго переделан**: палитра из угольной стала костяной (`#4A3B2E…#D9D0BA`), рёбра наружу
  (три пары дуг), рваные лоскуты шкуры, «птичьи» ноги, лосиный череп с **чёрными глазницами**.
  66 кубоидов + отдельная геометрия глаз.
- **Текстуры**: в `geo_model_lib` появились узоры — `dapple` (яблоки на шкуре коня), `bars` (ряды
  перьев), `strands` (пряди гривы), `bare` (просветы кожи между костями), `vein` (прожилки на костях).
  Раньше атлас был просто залит одним цветом с шумом — отсюда «пластилиновый» вид.
- **Светящиеся глаза у Вендиго**: новый `client/WendigoRenderer.java` рисует `geo/wendigo_eyes.json`
  ванильным `RenderType.eyes` на полной яркости (болотный огонь), как у Морока.
- Листы для проверки: `reports/pegasus_model_sheet.png`, `reports/wendigo_model_sheet.png`,
  `reports/morok_model_sheet.png`.

## v0.39.2 — найдена причина «леса из двух деревьев»: крона считалась стеной

Прогон #380 (v0.39.1) закрыл почти всё: **провалов 4 из 88**, Морок и Лиоплевродон в порядке,
таймаут шага клиента больше не мешает (прогон дошёл до конца), `fangs=17`, `carpets=62`.
Но лес Пади оставался подозрительно неизменным: `trees=2`, `leaves=219`, `brambles=0` — как и до
уплотнения решётки.

- Причина в `MorokHollow.groundOf()`: он ищет уровень мерзлоты сверху вниз и **обрывался на любом
  блоке, который нельзя заменить**. Листва, бревно, колючка, клык и ковёр — всё это «нельзя заменить»,
  поэтому под уже выросшим пологом поиск земли возвращал «пусто», и **новые деревья и колючки
  не появлялись там, где крона уже сомкнулась**. Чем denser лес — тем меньше деревьев получалось.
- Теперь «свои» растения Пади (листва, бревно, очищенное бревно, колючки, клыки, ковёр) и всё
  заменяемое просто **пропускаются**, а поиск продолжается до настоящей земли. Камень, вода и
  постройки по-прежнему обрывают поиск.
- Это же чинит и подлесок: колючки теперь растут под пологом, а не только на открытых полянах.

## v0.39.1 — Морок в игре подтверждён, бор стал бором

Прогон #378: **Морок работает** — `alive=1 spawned=true model_boxes=50 bones=8 atlas=256`,
`eye_boxes=2 eye_atlas=16 glowing_eyes=true`, `spawn_morok=1`, `biome=riftworld:morok_hollow`,
кадр `152_v39_morok_night_hunter` снят. Пегас тоже починился (`alive=1 spawned=true`).

Оставался один честный провал: **лес Пади редкий** — `trees=2` при гейте `>= 6`.
- `MorokHollow.treeHere()` переведён с решётки 7×7 на **5×5** (плотность 1.3 % → 2.5 % столбцов):
  в круге радиуса 32 это ~80 стволов вместо двух. Кроны смыкаются в сплошной полог — то, что и
  нужно от страшного туманного бора.
- **Колючки** `bone_bramble`: полоса вероятности была 2.5 % (0.86…0.885) и почти всегда упиралась
  в склон — в отчёте их 0. Расширена до 0.78…0.90, кущи по 6–10 штук.
- Проба `v37_morok_natural` считает в окне высот `ground-20 … ground+30` (рельеф Пади неровный)
  и грузит до 26 чанков — раньше на круге радиуса 32 часть колонок просто не была загружена.
- **Главная причина «пропавших» кадров 151/152 найдена:** шаг клиента упирался в
  `timeout-minutes: 50` (прогоны #374, #375, #378 — во всех аннотация «has timed out after 50 minutes»),
  и всё, что шло после обрыва, не выполнялось. Лимит шага поднят до **95 минут**, лимита прогона — до 150.

## v0.39.0 — Морок: свой хоррор-моб Пади вместо вендиго

По просьбе: не вендиго, а **своя тварь — резкая, не идёт наперед, редко днём, часто ночью, с горящими глазами**.

**Новый моб `riftworld:morok`** (`entity/MorokEntity.java`)
*(Раздел исторический: Морок удалён полностью в v0.57.0.)*
- **Не идёт напролом.** Цель `StalkGoal`: держит дистанцию 4–9 блоков и **кружит** вокруг жертвы,
  меняя сторону каждые 1–2 секунды; вблизи отходит вбок, вдали подходит по дуге.
- **Резкий.** Короткие **рывки** (8 тиков ускорения 0.62 блока/тик) и **моргание за спину**:
  раз в ~3.5 с, если цель держит дистанцию, Морок телепортируется на 3–6 блоков позади неё
  (частицы `soul` + `soul_fire_flame`, звук эндермена).
- **Редко днём, часто ночью**: `MorokFaunaKeeper` — шанс **0.05 днём и 0.45 ночью**, до 3 на игрока,
  14 на измерение, спавн в тумане на 12–40 блоках (не под носом). В биоме он же главный монстр:
  `spawners.monster` weight 36 + `spawn_costs`, вендиго понижен до 1 на игрока (редкий гость).
- **Горящие глаза.** Тело — `geo/morok.json` (8 костей, 50 кубоидов), глаза — отдельная геометрия
  `geo/morok_eyes.json`, которую `client/MorokRenderer.java` рисует ванильным **`RenderType.eyes`**
  с `LightTexture.FULL_BRIGHT`: в полной темноте видно два раскалённых уголька. Никаких своих
  шейдеров — совместимо с `ShaderCompat`.
- **Страшный**: удар даёт «тьму» (10 с) и «тошноту» (7 с), звуки — ворденовские на повышенной
  частоте (вой, шаги, сердцебиение при появлении). HP 42, урон 7, скорость 0.37 (быстрее вендиго),
  не горит на солнце, дропает `morok_ember` (раскалённый уголёк, RARE) + светопыль.

**Ассеты**
- `tools/rift/gen_v039_morok_model.py` → `geo/morok.json`, `textures/entity/morok.png`,
  `geo/morok_eyes.json`, `textures/entity/morok_eyes.png` (16×16 раскалённый уголь);
  оффлайн-лист ракурсов — `reports/morok_model_sheet.png`.
- Предметы: яйцо призыва `morok_spawn_egg` (в креатив-табе), трофей `morok_ember`
  (текстура `textures/item/morok_ember.png` + модель), переводы ru/en, `entity.riftworld.morok`.

**Проба и кадр**
- `v39_morok`: переводит мир в ночь (и возвращает время), ставит Морока на настоящей мерзлоте Пади,
  печатает `model_boxes`, `eye_boxes`, `glowing_eyes`, `spawn_morok`, `day_chance`/`night_chance`.
- Гейты: `alive >= 1`, `model_boxes >= 40`, `eye_boxes >= 1`, `glowing_eyes=true`,
  `spawn_morok >= 1`, `biome == riftworld:morok_hollow`. Кадр — `152_v39_morok_night_hunter`.

## v0.38.6 — кадры Пади и Лиоплевродона сняты, два счётчика исправлены

Прогон #375 (v0.38.5) впервые дошёл до нужных проб: **`biome=riftworld:morok_hollow`, `morok_weight=0.61`,
`fog=true`, `natural=true`**, спавнеры `spawn_wendigo=1`, модель `model_boxes=66 bones=10 atlas=512`.
Кадр `150` — настоящий туманный бор (сплошная хвоя, конусные кроны, снежинки). Осталось три дефекта, все в пробах:

- **`trees=0` при живом лесе** — off-by-one: `landSpot` отдаёт первый ВОЗДУХ над поверхностью
  (`getHeight`), значит первый блок ствола стоит ровно в этой точке, а мерзлота под ним на `y-1`.
  Счётчик проверял `y+1` → стволов всегда ноль, и гейт `blocks >= 260` падал. Исправлено.
- **`v34_pegasus alive=0`** — Пегас летающая тварь: пока шла съёмка, он улетал из кадра,
  а если точка попадала под крону — задыхался в блоках. Теперь чистится карман 3×3×3, ставится
  мерзлота под ноги, спавн фиксируется `NoAI`, а «жив ли» проверяется **по ссылке на сущность**,
  и только потом по AABB ±12. В строку добавлен `spawned=true/false`.
- **Шаг клиента снова упёрся в 50 минут** (#375) — виноват не поиск точки, а **бассейн**:
  пробы `v32`/`v38` строили по 18 000 блоков воды `setBlock(..., 2)`. В море Элисара вода уже есть
  (проба `/riftsea`: дно ~10, вода до 62), поэтому бассейн убран — вместо него грузятся 3×3 чанка.
  Счёт леса идёт в радиусе 32 блока с лимитом 20 форсируемых чанков.

## v0.38.5 — почему прогон #374 остался без кадров (и это исправлено)

Прогон #374 не дошёл до Пади и Лиоплевродона: шаг клиента упёрся в лимит **50 минут**, и все пробы
после точки обрыва вернули пустоту (`не нашёл структуру ( )`, `деревьев 0`).

- **Перебор чанков урезан.** В v0.38.4 поиск точки Пади форсировал до **60 чанков**, а счёт леса —
  до 49 (`radius 48`): генерация дальних чанков с гигантскими структурами съедала минуты.
  Теперь `landSpot` грузит **не больше 9** чанков (точка + 8 соседей через 16 блоков), а счёт леса
  идёт в радиусе **24** блоков с лимитом **16** чанков — для гейтов `trees >= 6` и `leaves >= 120`
  этого с запасом (одно дерево на 49 блоков ⇒ ~37 стволов в круге).
- **Блок Пади и Лиоплевродона стоит ПЕРВЫМ** среди тяжёлых проб (сразу после рифов и DT), а не после
  цитадели, театра и гавани. Даже если прогон снова оборвётся, кадры `146`–`151` и все гейты
  `v0.32`/`v0.34`/`v0.35`/`v0.36`/`v0.37`/`v0.38` уже сняты и посчитаны.
- Функция `probe_and_shot_struct` поднята выше блока (иначе ранние пробы её не видели) — проверено `bash -n`.

## v0.38.4 — Лиоплевродон переделан по-настоящему (и камеры больше не целятся в хвост)

Прошлая модель всё ещё читалась как «самолёт с ластами»: ласты торчали в одной
горизонтальной плоскости, голова была меньше торса, а брюшные коробки светились белой полосой.

**Анатомия** (`tools/rift/gen_v033_liopleurodon_model.py`)
- **Голова = четверть длины**: череп 26×23×18 ед., затылок, верхняя челюсть 18 ед. с кончиком-розеткой,
  нёбо тёмной полосой, нижняя челюсть с подбородком. Между челюстями оставлен просвет 4 ед. — **пасть видно сбоку**.
- **Оскал**: верхние клыки висят из челюсти, нижние торчат вверх, ряды идут по наружной кромке (зубов 24).
- **Торс бочкообразный**: три сегмента по длине × три яруса по высоте (узкая спина 18 / широкий бок 28 /
  узкое брюхо 22), плюс низкий спинной киль — сверху и сбоку силуэт круглый, а не «доска».
- **Ласты смещены назад и вниз** и собраны из трёх сужающихся сегментов, каждый следующий уходит назад:
  сверху это вёсла, а не крылья. Задние короче передних (у плиозавров гребут в основном передние).
- **Хвост короткий** с вертикальным плавником (верхняя лопасть 15 ед., нижняя 9).
- Итог: **66 кубоидов / 10 костей**, атлас 512×512 (в 256×256 новая детализация не влезает),
  `render_scale 0.844` → **8.6 блока** в длину.
- Брюшные коробки перекрашены: светлым остался только низ, бока — `#7C8B96` (белая полоса ушла).

**Камеры проб** (`world/SeaProbeCommand.java`)
- Новый `poseCam(...)`: позиция камеры считается **в системе координат животного** (вперёд к носу / вбок / вверх).
- `v38_liopleurodon_jaws`: прицел в голову (нос смотрит в −X), камера спереди-сбоку в 4.7 блока — на кадре
  `151` прошлой итерации крупным планом оказывался хвост, потому что камера стояла с +Z «на глаз».
- `v32_liopleurodon`: весь зверь в кадре с дистанции 14 блоков, три четверти спереди.

**Поиск точки Пади стал честным и самодиагностирующимся** (`MorokHollow.landSpot`)
- Раньше брались 17 точек вокруг кольца региона, и если ни одна не была «одетой», проба
  откатывалась на (1200, 820) — точку вообще вне Пади (в #373: `regions=49 land_regions=49`,
  но `natural=false`, потому что `dressed` не нашлось).
- Теперь сканируется **сплошная решётка по диску региона** шагом 16 блоков с форсированием
  не более 60 чанков, и каждая точка проверяется по-настоящему: `weight >= 0.55`, `landAt`,
  верх выше океана, верхний блок — мерзлота Пади, **и биом в точке = `riftworld:morok_hollow`**.
- В отчёт пишется `search=[pts=…,land=…,above=…,rime=…,morok=…,chunks=…,region=…,R=…]` — сразу
  видно, на каком шаге цепочка рвётся (регион? суша? поверхность? биом?).


## v0.38.3 — Падь наконец стоит на суше (и лес считается по-настоящему)

Прогон #372 закрыл две из трёх проблем, но показал главную: **биом физически отсутствовал**.
- `v37_morok_natural` всё ещё печатала `morok_weight=0.00`, `biome=riftworld:elisar_city`, то есть
  `findLandRegion()` не нашёл **ни одного** региона Пади на суше в 17×17 ячейках `SUPER` (±10 кв. км).
  Причина: регионы Пади ставились «где попало» по сетке, а `ElisarBiomeSource` красит в Падь
  только там, где есть остров — то есть все регионы оказывались над открытым океаном.
- Теперь `MorokHollow.gen()` требует, чтобы регион **задевал сушу**: `touchesLand()` проверяет
  24 колонки в кольцах 0.75/0.55/0.35 радиуса через `WildIslands.cell(...)` — тот же примитив,
  которым пользуется `FloatingIslands`. Это чистая математика по сетке 160×160 с кэшем: ни
  `CityPlan.islandAt`, ни построения тайлов, поэтому залипания из v0.38.1 (прогон #371) не вернутся.
- `landAt(x, z)` — публичная проверка «здесь остров» через 9 соседних ячеек; на ней работают
  и `touchesLand`, и поиск точки для проб.
- **Счёт леса больше не врёт**: `v37_morok_natural` сначала грузит кольцо чанков 6×6 вокруг точки
  (`level.getChunk`). Раньше считался только тот чанк, где стоял игрок, — отсюда `trees=2` при живом лесе.
- Диагностика в отчёте: `regions=` и `land_regions=` — сразу видно, сколько регионов Пади рядом
  и у скольких из них есть суша (если `0` — биом не поставился, и это видно до гаданий).

## v0.38.2 — почему пробы врали и почему сервер залипал (исправлено)

Прогон #371 (v0.38.1) показал две настоящие ошибки — обе в моём же коде, обе исправлены.

**1. «Точка Пади» вообще не лежала в Пади**
- `v37_morok_natural` била в фиксированную точку `(1200, 820)` и печатала `morok_weight=0.00`,
  `biome=riftworld:elisar_city`: в этой ячейке `SUPER` региона Пади просто нет (шанс 0.38, плюс
  отсев по чужим структурам). Деревья «находились», потому что проба ставила себе платформу сама.
- Теперь `MorokHollow.findLandRegion()` перебирает ближние ячейки `SUPER`, берёт первый регион,
  у которого в кольцах 0.70/0.50/0.30 радиуса есть **и вес ≥ 0.55, и настоящий остров**
  (`CityPlan.islandAt`), а `landSpot()` ищет рядом уже «одетую» мерзлоту (изморозь, пепельный мох,
  мёрзлая земля). Бюджет — 900 проб, чтобы поиск не растянулся.
- Проба `v36_morok_biome` и кадр `149` используют тот же поиск, поэтому показывают живую чащу, а не пустое море.

**2. Проверка суши внутри `gen()` вешала сервер**
- В v0.38.1 я добавил `hasLand()` прямо в `MorokHollow.gen()` — то есть карта островов
  (`CityPlan` → `WildIslands.tileCandidates` → построение тайлов) вызывалась **из пути генерации чанков**.
  Прогон #371 залип на `/riftbiome crystal`: сервер перестал отвечать по RCON, и все пробы после этого
  вернули пустоту (`островов=0`, `биом ?`).
- Проверки карты островов из генерации убраны полностью — теперь они только в пробах.

**3. Кроны бледных сосен читались как чёрно-белый «шум»**
- `morok_leaves` наследовала 31 % прозрачных пикселей от ванильной листвы: сквозь дырки в тумане
  светило белое небо (кадр `150` в v0.38.0). Теперь альфа принудительно 255, палитра хвои поднята
  на пару ступеней (`#141C18 … #43584C`), изморози 5 % вместо 30 %.
- Крона собирается **конусом из 5–7 ярусов через 2 блока** (радиус 4→1 у патриарха, 3→1 у сосны)
  с рваной кромкой, а не одной плоской плитой — силуэт как у ели, а не «шляпа на палке».

**4. Модель Лиоплевродона доказывается цифрами, а не литералом**
- `geoStats()` читает `assets/riftworld/geo/<name>.json` **прямо из файла мода**
  (`ModList.getModFileById("riftworld").getFile().findResource(...)`): в прогоне #370 серверный
  `ResourceManager` не отдал нестандартный каталог `geo/`, и проба печатала `model_boxes=-1`.
- Пробы `v32_liopleurodon` и `v38_liopleurodon_jaws` перед съёмкой убирают ранее выставленных
  животных (`discard`), вешают `NoGravity` и обнуляют `xRot`, камера отодвинута на 13 блоков —
  на кадре `151` прошлой итерации звери лежали кучей на боку в песке.

## v0.38.0 — Мороковая Падь оживает: настоящий бор, спавнеры биома и туман в конфиге

**Биом «Мороковая Падь» больше не декорация** (`world/ElisarChunkGenerator.java`, `world/MorokHollow.java`)
- Раньше в `morok_hollow.json` стояло `"spawners": {}` и `"features": []`, а в чаще росли только
  одинаковые «палки с шапками» по решётке 7×7. Теперь декор строится слоями, как у ванильного бора:
  - **патриарх** — ствол 2×2, 15–22 блока, широкая рваная крона из четырёх ярусов (~14 % деревьев);
  - **бледная сосна** — 1×1, 9–17 блоков (основная масса);
  - **сухостой** — обломанный ствол без кроны, иногда с косой веткой;
  - **поваленный ствол** — бревно на земле вдоль X или Z, 4–7 блоков, иногда с нашлёпкой мха;
  - **колючки** `bone_bramble` — пластом по земле, кущами по 4–8;
  - **ледяные клыки** `ice_fang` — группами на решётке 13×13.
- Новый `MorokHollow.groundOf()` ищет уровень мерзлоты в готовом чанке (карта высот не годится:
  декор ставится после рельефа), `MorokHollow.landSpot()` находит **настоящую сушу** внутри Пади.

**Спавнеры биома** (`data/riftworld/worldgen/biome/morok_hollow.json`, `world/PeacefulFaunaKeeper.java`)
- `"monster": wendigo` (weight 24, 1–2) и `"creature": pegasus` (weight 6), плюс `spawn_costs` для вендиго.
- Без `SpawnPlacementRegisterEvent` ванильный `NaturalSpawner` **никогда** не берёт модного моба из списка
  биома — поэтому теперь для Вендиго (ON_GROUND, только мерзлота Пади + темнота ≤ 7) и Пегаса
  (ON_GROUND, живая трава/мох + свет ≥ 8) зарегистрированы правила постановки.
- Частицы мглы в биоме: `snowflake`, вероятность 0.045 (было 0.02), музыка — `soul_sand_valley`.

**Мгла Пади вынесена в конфиг** (`RiftConfig.java` → `config/riftworld-atmosphere.toml`)
```toml
[morok]
  fogNearBlocks = 6.5    # ближняя граница мглы в блоках
  fogFarBlocks  = 54.0   # сколько вообще видно в чаще
  color         = "#C9D6D8"
  colorStrength = 0.94
```
- `ElisarSky` больше не держит числа в коде: игрок может сделать биом проходимым или, наоборот, утопить его в тумане.

**Лиоплевродон — модель пересобрана второй раз** (`tools/rift/gen_v033_liopleurodon_model.py`)
- Найдена и исправлена ошибка прошлой сборки: **челюсти были перепутаны по Y** (ось Y растёт вниз, поэтому
  «нижняя» челюсть оказывалась на темечке, а зубы торчали из носа вверх). Теперь верхняя челюсть сверху,
  нижняя снизу, тёмное нёбо между ними, а **клыки идут по наружной кромке** челюстей — оскал читается
  с любого ракурса.
- Силуэт стал плиозавровым: торс 24×30 ед. (было 18×23 — «доска»), хвост вдвое короче, шея толстая и
  короткая, череп крупный (20×22×16), морда узкая и длинная.
- **61 кубоид / 10 костей**, атлас 256×256, `render_scale 0.956` → **9.0 блока** в длину.
- Упаковка UV переписана с «полок» на **skyline**: после утолщения торса полковая упаковка перестала
  влезать в атлас (переполнение), skyline заполняет его плотно и без наложений.

**Пробы и кадры** (`world/SeaProbeCommand.java`, `tools/ci/client_check.sh`)
- `v32_liopleurodon` больше не печатает `model_boxes=53` литералом: число кубоидов и костей читается
  из `geo/liopleurodon.json` (`geoStats`), иначе цифра в отчёте ничего не доказывала.
- Новая проба `v37_morok_natural` — **ничего не строит**, а считает выращенное генератором: стволы,
  листву, колючки, клыки, ковры, а также читает спавнеры биома из `MobSpawnSettings`. Камера — с земли.
- Новая проба `v38_liopleurodon_jaws` — крупный кадр головы вплотную.
- Гейты: `trees >= 6`, `leaves >= 120`, `brambles >= 3`, `fangs >= 2`, `biome == riftworld:morok_hollow`,
  `spawn_wendigo >= 1`, `model_boxes >= 60`, `bones == 10`.
- Кадры: `150_v38_morok_natural_forest`, `151_v38_liopleurodon_jaws_closeup`.

## v0.37.0 — Лиоплевродон заново, честный рендер модели и настоящий туман Пади

**Модель Лиоплевродона пересобрана по референсу** (`tools/rift/gen_v033_liopleurodon_model.py`)
- Пропорции плиозавра: корпус 18×23×50 ед. (было 14×18×50 — «плоская доска»), череп 14×17,
  челюсти с **оскалом по всей длине морды** (два ряда клыков), надбровные гребни, четыре веслообразных
  ласта с толстым основанием и скошенным назад кончиком, хвост из трёх сегментов с вертикальным плавником.
- 55 кубоидов / 10 костей, атлас 256×256 по честным UV-островкам (полковая упаковка, без наложений).
- `render_scale = 1.018` → **10.3 блока в длину**; хитбокс `4.4×2.6`, тень 2.2 (было 3.0×2.4).
- Превью без Minecraft: `python3 tools/rift/preview_mob_model.py liopleurodon`
  → `reports/liopleurodon_model_preview.png` (три ракурса: сбоку, 3/4, сверху-спереди).

**Честный оффлайн-рендер мобов** (`tools/rift/preview_mob_model.py`)
- Заменил прежний «плоский» превью-скрипт: перспективная камера, отсечение задних граней по нормали,
  **z-буфер** вместо сортировки, ламбертово освещение, **попиксельная выборка текстуры по UV**
  (видно шрамы, зубы, глаза и пятна — то, что рисует атлас).
- Работает для любой модели: `preview_mob_model.py wendigo`, `preview_mob_model.py pegasus`.

**Туман «Мороковой Пади» — теперь настоящий** (`client/ElisarSky.java`)
- Раньше биом был, а мглы не было: `fog=true` в пробе стояло «по умолчанию».
- Теперь вес мглы считается из `MorokHollow.weight()` со сглаживанием по времени (0.08/кадр, без «щелчка»
  на кромке биома): туман сжимается до **near 6.5 / far 54** и красится в холодный костяной `#C9D6D8`,
  как в концепте. Работает и в ванили, и при активном шейдерпаке.

**Пробы и кадры** (`tools/ci/client_check.sh`, `world/SeaProbeCommand.java`)
- `v32_liopleurodon`: съёмка в расчищенной «аквариумной» воде (ровный песчаный пол, подсветка по краям,
  камера вплотную, два животных) — вместо прежнего кадра в мутной синеве.
- `v36_morok_biome`: Пегас, Вендиго и кадр биома теперь ставятся **в настоящую Падь**
  (поиск региона `morokSpot`), а не в ясное небо над городом; проверяется реальный биом и вес мглы.
- Новый гейт: `fog=true` для Пади → FAIL, если туман не включается.

## v0.32.0 — Лиоплевродон: модель, текстура и поведение хищника глубин

**Моб** (`entity/LiopleurodonEntity.java`, `riftworld:liopleurodon`, `WATER_CREATURE`)
- 12 блоков в длину, 90 HP, укус 6 ❤, 12 урона по атрибутам, сопротивление отбрасыванию 0.85.
- Засадник: патрулирует вокруг своей точки дома, игрока в воде в радиусе 24 берёт в прицел и делает рывок
  (до 0.62 блока/тик ≈ 9 бл/с), кусает и **тянет вниз** (медленность III + импульс вниз).
- **Слепнет от света**: если рядом с жертвой освещение > 10 — теряет цель на 3 секунды.
- Вне воды тонет и исчезает через 20 секунд; иначе живёт только в глубокой воде (≥ 20 блоков).
- Дроп: `liopleurodon_tooth` (всегда) + `sea_scale` (0–2, с шансом от «Добычи»).
- Спавн: `SeaLifeKeeper` — редко (5 % на тик смотрителя), только глубина ≥ 20 блоков, не более 6 на измерение.
- Яйцо призыва: `liopleurodon_spawn_egg` (творческая вкладка мода).

**Модель** (`assets/riftworld/geo/liopleurodon.json`, `tools/rift/gen_v032_liopleurodon.py`)
- 10 костей / 23 кубоида в ванильном стиле: длинная крокодилья морда с двумя рядами зубов и челюстью,
  глаза, четыре ласта (передние длиннее), хвост из трёх сегментов + вертикальный плавник.
- Анимация на клиенте: ласты гребут, хвост машет волной, голова чуть покачивается — пакетов не тратит.
- Текстура 256×256 нарисована по **реальной UV-раскладке** кубоидов: тёмно-синяя спина → сизые бока →
  светлое брюхо, шрамы, пятна, зубы с десной, чёрные глаза (как на референсе `03_ref_liopleurodon.png`).
- Рендер: `client/LiopleurodonRenderer.java` (та же JSON-модель-система, что у рыб мода).

**Проверка**: проба `/riftstruct v32_liopleurodon` ставит живого моба в глубокой воде Элисара и снимает кадр
`146_v32_liopleurodon_deep_water.jpg`, гейт `blocks>=800`, `sub_air=0`.

## v0.33–0.36 — Лиоплевродон заново, Пегас, Вендиго и биом «Мороковая Падь» в мире

**v0.33.0 — модель Лиоплевродона пересобрана (`tools/rift/gen_v033_liopleurodon_model.py`).**
- 53 кубоида вместо 23: длинная крокодилья морда с двумя рядами зубов, гребень на спине,
  четыре веслообразных ласта, хвост с вертикальным плавником, глаза и ноздри.
- Честные **UV-островки**: у каждой коробки своя ванильная развёртка (2d+2w) × (d+h),
  упаковка полками без наложений, атлас 256×256 (проверка наложений — assert в генераторе).
- Текстура по референсу `reports/mob_refs/03_ref_liopleurodon.png`: тёмно-синеватая спина,
  светлое брюхо, шрамы, тёмные пятна. Хитбокс 3.0×2.4, тень 2.2.
- Превью без Minecraft: `python3 tools/rift/preview_liopleurodon.py liopleurodon 5.4`
  → `reports/liopleurodon_model_preview.png`.

**v0.34.0 — Пегас (`riftworld:pegasus`), земля/воздух.**
- JSON-модель `geo/pegasus.json` (10 костей, 49 кубоидов) + атлас `textures/entity/pegasus.png`:
  белая шкура, седая грива и хвост, широкие маховые крылья, копыта.
- Приручение яблоками, затем седло; всадник сидит **на седле** (`getPassengersRidingOffset = 1.15`).
- Управление **мышкой**: `travel()` ведёт полёт по взгляду всадника (наклон вниз — снижение,
  Shift — быстрое снижение, спринт — скорость 0.92 вместо 0.62). Никаких надписей в чате.
- Дроп: 1–3 пера пегаса. Спавн: только живые биомы (Аметистовые холмы, Висячие сады, Роща Сизо),
  по одному, не больше 2 рядом (`world/MorokFaunaKeeper`).

**v0.35.0 — Вендиго (`riftworld:wendigo`), хозяин Пади.**
- JSON-модель `geo/wendigo.json` (8 костей, 51 кубоид) + атлас: измождённая фигура, лосиный череп,
  ветвистые рога, рёбра наружу, светящиеся глазницы, когтистые руки до колен.
- Удар накладывает тьму на 12 с; слышит бег (спринт в 40 блоках = цель); не горит на солнце;
  дроп — рог вендиго + кости. Спавн только в тумане Пади, ночью втрое чаще.

**v0.36.0 — биом «Мороковая Падь» в генерации мира.**
- `world/MorokHollow`: сетка 1240, ~4 региона из 10, радиус 150–240, рваная кромка шумом;
  не пересекается с пепельными угодьями, разломами, холмами, садами, Рощей Сизо, Туманным данжем,
  Белым городом и цитаделью Blacktide.
- Поверхность диких островов перекрашивается в мерзлоту (`rive_grass`, `frozen_soil`,
  пепельный мох, ковры, редкие ледяные клыки), сверху ставится разреженный бледный бор
  9–17 блоков (`morokTrees`, решётка 7×7).
- Биом `riftworld:morok_hollow` (туман `#C9D6D8`, небо `#8FA3A8`, снежинки, mood-звук) подключён
  в `ElisarBiomeSource` и `dimension/elisar.json` — `/locate biome riftworld:morok_hollow` работает.
- Новые пробы CI: `v34_pegasus`, `v35_wendigo`, `v36_morok_biome` (+ кадры 147–149).

## v0.31.0 — «Мороковая Падь»: 27 блоков нового биома в игре

Новый биом из концепта (`reports/biome_concept_morok_hollow/`) заведён в мод **не картинками, а блоками**:
всё в ванильных формах, только свои 16x16 текстуры, как и требовалось («без прямо супер модели»).

**Что добавлено (27 блоков, `registry/MorokBlocks.java`)**
- Дерево: `morok_log` / `morok_wood` / `stripped_*` (обтёсываются), доски, ступени, плита, забор, калитка,
  дверь, люк, нажимная плита, кнопка, `morok_leaves`, `morok_sapling`.
- Земля: `frozen_soil`, `rime_grass` (нижняя грань — мёрзлая земля), `pale_moss_block`,
  `pale_moss_carpet` (8-соседние формы), `ice_fang`, `bone_bramble`.
- Руины: `cracked_rime_bricks` + ступени/плита/ограда, `rime_brick_pillar`.
- Свет: `fog_lantern` — холодный фонарь, свет 7 (в тумане виден, но не «прожектор»).

**Ассеты**: `tools/rift/gen_v031_morok.py` — чистый Python (PIL нет): читает 24 PNG-шаблона мода,
перекрашивает по палитре концепта (кость `#D9D2C4` + трещины `#1B1B1F`, хвоя `#4A5F58`,
мёрзлая земля `#22262B`, мох `#9FAFA6`, лёд `#BBD6E4`, свет `#8FF0F0`), добавляет трещины и изморозь,
клонирует ванильные blockstates/модели/лут-таблицы (150 файлов) и пишет практические крафты.

**Крафты (24 рецепта, по правилу «всем, кроме лабораторных и очень редких»)**:
1 бревно → 4 доски (жёсткое правило мода), 6 досок → 3 двери, ступени/плита/забор/калитка/люк/плита/кнопка,
мёрзлая земля из почвы + льда, мох ↔ дёрн, морозный кирпич из земли + пакованного льда,
фонарь из железа + факела, ледяной клык из пакованного льда, колючник из костной муки + палки.

**Теги**: 54 записи в ванильные теги (`logs`, `planks`, `leaves`, `saplings`, `wooden_*`,
`mineable/axe|pickaxe|shovel`) — правильная скорость копания и совместимость с рецептами.

**Проверка без сборки**: `tools/rift/verify_v031_morok.py` — все blockstates → модели → текстуры → PNG 16x16 RGBA,
лут-таблицы и ссылки рецептов: `OK, 0 ошибок`.

## v0.30.0 — герметичные стены и проходимые лестницы замка, крафты всем блокам, живое управление драконом

**Цитадель Чёрного утёса (Blacktide)**
- Новый проход-ремонт `repair_defects()` в `tools/rift/gen_blacktide_citadel.py`: 4 линии защитных куртин
  герметичны (`wall_breaches=0`), углы/окна соборной оболочки закрыты (434 ячейки), у круглого купольного
  здания появился настоящий сквозной вход с юга (из амбулаториев) и с севера (с террасы) — `rotunda_door=48`.
- Лестницы: снят «лишний блок» над каждой ступенью (`stairs_jammed=0`, вычищено 813 блоков),
  заново прорезаны уличные пандусы (восточный скальный марш и западный каузей, который теперь доходит
  до ворот в стене), открыт второй этаж (двери из галерей в хор) — все 28 винтовых лестниц проходимы.
- **Все двери башен теперь смотрят ВНУТРЬ** (в двор/королевство), а не наружу.
- Внутри главный зал и Ротонда по-прежнему строго симметричны (`hall_sym_mismatches=0`),
  снаружи — асимметричный 2-уровневый остров (`ext_asym=120 730` вокселей), `0` `gilded_blackstone`.

**Структуры, волны и руда**
- Убраны все «закреплённые на 100 %» ячейки: Пепельные угодья, их постройки, Хрустальные разломы,
  колоннада/кузня, Алтарь Векового Древа, Обсерватория Фиолетовых Ветров и свайные деревни
  спавнятся честным случайным шансом.
- Летающие Перевёрнутые башни спавнятся заметно чаще (ячейка `620 → 410`, шанс `0.62 → 0.78`).
- У Пепельной колокольни и кургана больше нет искусственного круга вокруг — только узкая тропа между ними.
- Острова радиусом `R < 16` больше не оставляют волн на воде вообще; крупные — по-прежнему синхронные и в
  пределах дальности прорисовки.
- Руды меньше: монетная руда в Верхнем мире `7 → 3` попытки на чанк, жила `8 → 5`, порог жил на островах
  `0.805 → 0.895`, выход `0.68 → 0.24`; в морском дне аналогично.

**Крафты**
- `tools/rift/gen_v030_recipes.py`: практические ванильные крафты **304 из 343** блоков мода, кроме
  лабораторных и очень редких (`0` рецептов на лабораторию, `0` на редкие, `0` коллизий с ванилью).
  Добавлены рецепты мебели, фонарей, вывесок, кристальных/коралловых блоков и т. д.

**Бумажный дракон**
- Полёт верхом считается на клиенте в `Entity.travel()` — мышь мгновенно задаёт курс и тангаж, без резинки.
- Всадник сидит **на подушке седла** над позвонками `spine[4..5]` (учтён подъём модели `+bbHeight*0.45`),
  а не внутри тела.
- Убраны все всплывающие надписи вида «дракон спускается» / «дракон приручён» — только звук и частицы.

**CI**
- Новые проверки в `tools/ci/client_check.sh`: `wall_breaches=0`, `stairs_jammed=0`, `rotunda_door>=8`,
  плюс прежние `climbed_towers`, `sub_air=0`, `gilded=0`.


## Рев 15.4 — «Фиолетовые холмы видно, а не дымка; аддон DT наконец сажает в луга»

Итерация 46 (прогон #208) закрыла вопросы по генерации: биом находится (`/locate biome riftworld:violet_hills`
→ `[1410,108,258]`), фичи есть (`dt_features=4 has_dt=true biome_y0=riftworld:violet_hills`), релиз v0.15.0
опубликован. По кадрам 49–51 остались три конкретные беды, они и исправлены.

**1. Луг был «посыпан белой крупой».** Три причины, все три устранены:

* **поверхность** была нашим `elisar_soil` (#A69F93, кремово-серая пыль), а трава — `elisar_tall_grass`
  (#C8C3B7, почти белая и не тинтуется биомом). Теперь дерн луга — **ванильный `grass_block`**: его верх и
  бока красит `grass_color` биома (0x9DB36F, шалфейная зелень), а борозды между грядами — **`coarse_dirt`**,
  тёмная вспаханная полоса, как между рядами на референсе `reports/refs_rev4/04_violet_hills.png`;
  газон — ванильная короткая трава (`Blocks.GRASS`), тоже тинтуемая;
* **текстуры цветов были серо-зелёными** (#627075 у `violet_bloom`, #63756B у `lilac_bloom`, #909E90 у
  `pale_bloom`) — на кадрах они и читались как серая крупа. Все три перекрашены в сирень с сохранением
  альфа-маски (тёмный #3E2670 → светлый #9B7BE2 и т.д.);
* **22 % клеток гряды получали сверху `pale_bloom`**. Теперь 58 % `violet_bloom`, 35 % `lilac_bloom`,
  7 % `pale_bloom`; сами гряды плотнее (82 % гряды / 18 % борозды), на кромке каждого яруса зелёная
  подстриженная полоса (было 30 % клеток, стало 50 %).

**2. Кроны были «кубами на палке».** `violetUmbrella()` переписан: вместо почти-шара радиуса 3.9 — **плоский
широкий зонт** из 6 наложенных эллиптических ярусов (радиус 5.6–7.0, сжат по глубине на 0.70–0.82), с рваным
контуром. Облака листвы на концах ветвей у этого вида отключены — они давали «шишки» рядом с зонтом. Деревья
стали выше (ствол 11–15 вместо 8–12), их 14–22 на луг вместо 9–14, шаг 14 блоков, чтобы зонты не срастались.

**3. Мусор в небе.** `debris()` больше не сыплет серые кубы над Фиолетовыми холмами и Сизо-рощей — на референсе
над полями чисто, а в кадре «летающие камни» читались как грязь.

**4. Dynamic Trees не сажал в лугах — нашёл и починил.** Итерация 47 (прогон #210) показала остаток:
`ground=82:elisar_soil soil_ok=true`, но `dt_species=none:{registryName=dynamictrees:null}` — то есть DT
выбирал для биома **пустой** вид, и в логах было `Error whilst loading LeavesProperties riftworlddt:violet:
[color] Could not get string from "12032992"`. Цвет в `leaves_properties/violet.json` был числом; DT ждёт
строку — теперь `"0xB79BE0"`, и правило `world_gen/default.json` для `riftworld:violet_hills` снова разрешается
в `riftworlddt:violet`. В итерации 46 было ещё хуже: `/riftdtwhy` печатал `ground=- soil_ok=false`, потому что наш
`DtGround` (он же `GroundFinder` для измерения) требовал НАД почвой строго воздух (рев 14.49), а в холмах над
каждой клеткой луга стоит растение без коллизии (лаванда, цветок, трава) — значит, все колонки отбрасывались,
и DT молча возвращал `FAIL_SOIL`. Теперь растение над почвой **убирается** (`clearAbove()`: пустая коллизия +
`canBeReplaced`), клетка становится свободной, дерево ставится. Вторым фиксом `dtWhy` перестал врать
`dt_species=err:IllegalAccessException`: методы DT-классов пакетно-приватные, поэтому рефлексия теперь ищет
метод по всей иерархии и вызывает `setAccessible(true)` — и показывает **имя вида**, который база DT выбрала
для биома.

**4a. НАСТОЯЩАЯ причина, почему аддон «ничего не менял» (рев 15.6).** Итерация 48 (прогон #213) дала
`dt_species=none:{registryName=dynamictrees:null}` при валидных видах в реестре: база DT не видела НИ ОДНОГО
правила нашего аддона. По исходникам DT 1.4.10 (`BiomePopulatorsResourceLoader.readPopulatorSection`) `apply`
читается только как **JSON-объект** (`mapIfContains(APPLY, JsonObject.class, …)`), а у нас он был **массивом**
`[{…}]` — правило молча отбрасывалось, селектор вида оставался `null`, и деревья не сажались ни в одном биоме
Элисара. Схема исправлена: `apply` — объект, `density` — список коэффициентов (`n*a+b`, радиус диска
`(1 − density)·9`), у рифа добавлен `heightmap: OCEAN_FLOOR_WG`, чтобы кораллы сажались со дна.
Заодно `leaves_properties/violet.json`: `"color"` должен быть СТРОКОЙ (`"0xB79BE0"`) — с числом DT писал
`Could not get string from "12032992"` и терял свойства листвы.

**4b. Вторая причина (рев 15.9).** После исправления схемы `/riftdtwhy` показал
`dt_species=handled:Species{registryName=riftworlddt:violet}`, но деревья всё равно не появлялись: у вида
`violet` **не было jo_codes** — файла `trees/riftworlddt/jo_codes/violet.txt`. DT генерирует дерево только по
готовому JoCode под радиус диска (`JoCodeRegistry.getRandomCode`), без кодов `Species.generate()` возвращает
`false` → `FAIL_GENERATION`. Коды скопированы из семейства `ambra` (радиусы 2–8, 84 строки) — вид `violet`
принадлежит этому же семейству, так что формы совместимы.

**4c. Если фича DT не сработает — сажаем сами (рев 15.11).** `/riftdtdbg` показывает по шагам, где
обрывается конвейер DT (диски Пуассона → грунт → вид → JoCode → `generate`). Параллельно аддон теперь
сажает деревья и кораллы **сам**: после ванильных фич в `applyBiomeDecoration` вызывается
`DtGround.plantChunk()`, который тем же публичным API DT (`LevelContext.create` → `TreeRegistry.findSpecies`
→ `GenerationContext` → `Species.generate`) ставит 1–2 динамических дерева на чанк в биомах аддона
(`violet_hills` → `violet`, `sizo_grove` → `sizo`/`giant_sizo`, `waterfall_gardens` → `sizo`,
`shallow_reef` → коралловые виды). Крона не выходит за соседний чанк (посадка в внутренние 8×8).
Это настоящие динамические деревья: растут, дают семена, листва — блоки `riftworlddt`.

**4d. Плотность и кораллы (рев 15.12).** Прогон #225 (итерация 51) — **0 провалов проб**: DT впервые
растёт в мире сам (`/riftdtdbg`: `discs=2 disc0_r=5 ground=82:grass_block handled=true codes=7[2..8×12]
code_for_r5=ok gen=true`), в холмах на r=32 стало 2059 блоков аддона. Но это оказался ЛЕС, а на референсе —
луг с редкими деревьями, поэтому плотность в `world_gen` для `violet_hills` снижена до `[0.05, 0.06]`
(радиус диска ≈ 8), а собственная посадка в холмах — с вероятностью 6 % на чанк. Коралловым видам
добавлены `sand_like`/`dirt_like` в пригодные почвы: DT ищет грунт по `OCEAN_FLOOR_WG` и находит **песок
дна**, а не воду, из-за чего раньше падал в `FAIL_SOIL`.

**5. Кадры биома снова общие планы.** В итерации 46 камера стояла в 16–18 блоках, в объектив попадал один клочок
поля и дымка. Теперь: (49) край луга с высоты +10 — террасы, гряды, зонты и церкви на гребне; (50) средний план
в 40 блоках; (51) от уровня глаз в лаванде. Плюс в `client_check.sh` появились три жёсткие проверки DT в лугах:
`ground` найден, `soil_ok=true`, `dt_species` не начинается с `err`.

## Рев 13 — «Подводные деревья, свет в пещерах, аддон DT на своих рельсах»

**1. Кораллы стали подводными деревьями.** По замечанию «пусть будут прям как подводные деревья,
с извилинами». Раньше растение собиралось из вертикальных колонн: ствол строго по линии, ветви —
ступеньки по диагонали, шапка на макушке. Новый `world/CoralGrove.java`:
* **извилистый ствол** — угол наклона медленно поворачивается ярус за ярусом, ствол змеится S-образно;
  у основания комель из трёх столбиков, чтобы дерево «стояло», а не висело на палке;
* **кривые ветви с развилками** — каждая ветвь дугой уходит вверх и на конце раскрывает 1–2 ветви
  следующего порядка; крона многоярусная, а не «палка с зонтиком»;
* **крона своя у каждого силуэта** — у рогов развилки с полипами на кончиках, у столовых — рваные
  **плиты** радиусом 2–3 блока в два яруса, у вееров — решётчатая пластина, у хлыстов — сужающийся
  кончик, у губок — гроздь трубок;
* **несколько отрезков в одной колонке** (ветвь проходит над ветвью), поэтому крона не сплющивается;
* **высоты абсолютные и считаются от дна колонки-хозяина** — на неровном склоне дерево больше не
  расползается на плавающие куски.

Чертежи кешируются по ячейке сетки 11×11, так что генерация чанков не проседает; посадка детерминирована
(одни и те же координаты — один и тот же сад). Проверка формы — оффлайн: `tools/rift/preview_coral.py`;
в игре — `/riftcoral` (высота, число блоков, колонн и украшений) + кадры `16_coral_tree*`.

**2. Пещеры перестали быть чёрным экраном.** `cave_glow` светит на **15** (было 11), наростов больше:
13% пола, 7% свода, 1.5% стен; заодно исправлен общий `MutableBlockPos` — раньше у состояния «под
ножкой» в проверку уходила позиция «над ножкой», и наросты ставились не туда.

**3. Рыбы плавают плавно.** Свой `travel()` вместо ванильной «сухой» физики, ограничение поворота
курса (2.4°/тик в мире, 4.2°/тик у хищника), лерп модуля скорости, доворот корпуса не быстрее
1.1°/тик по рысканью и 0.45°/тик по тангажу. Гео-модели переписаны: сегментные тела с плавниками,
купола медуз из шести колец вниз щупальцами, крылья ската из двух перьев, пасти с зубами по краю.

**4. Аддон Dynamic Trees.** Сломанное: краш NPE в `SoilProperties.getBlock()` (DT читал наши блоки
раньше, чем они регистрировались), «не найдены LeavesProperties для riftworlddt:sizo/ambra», и блоки
уезжали в namespace `dynamictrees` → 255 warning'ов `missing model`. Сделано: ранняя регистрация блоков
на `EventPriority.HIGHEST` (`registry/EarlyRegistrations`), обязательный `RegistryHandler.setup("riftworlddt")`
с проверкой, и `generate_seed`/`generate_sapling` у всех видов (семена `riftworlddt:*_seed` теперь
существуют и выдаются). Диагностика — команда `/riftdt`: печатает, где реально лежат блоки и предметы
аддона и какие семьи/виды/листву видит сам DT.

**5. CI стало диагностируемым.** Раньше шаг клиента падал «молча»: логи недоступны, артефакты не
скачать. Теперь каждая провалившаяся проба и каждая строка ошибки выводится **аннотацией GitHub**
(`::error::`) — причина видна прямо в API прогона; `missing model` считается отдельным счётчиком.

**6. Аддон DT наконец РАСТЁТ (Рев 13.7–13.18).** Симптом был такой: `/dynamictrees settree` отвечает
«Successfully set tree», а в мире появляется столбик из 6 блоков без единого листа, и `growpulse`
ничего не меняет. Причина оказалась в данных аддона, а не в командах DT:

* **`primary_thickness` был 3 вместо 1.** У Dynamic Trees `primaryThickness` — это радиус **кончика**
  ветви: как только радиус побега равен ему, рост превращается в листву и ветвление прекращается.
  У нас он совпадал с радиусом ствола, поэтому дерево «считало себя законченным» на первом же блоке.
  У ванильных семей DT умолчания — 1/2; теперь у `sizo`, `ambra` и `coral` так же.
* **`jo_codes` были только на радиус 2.** DT подбирает готовую форму по **точному** радиусу дерева,
  так что для радиусов 3..8 кода не находилось. Теперь у каждого вида лежат формы на радиусы 2..8
  (у кораллов — 2..5), а формы взяты у настоящих деревьев DT: «сизо» — стройное берёзовое,
  «амбра» — дубовое, «сизо-великан» — джунглевое.
* **`settree` сажает в координату ROOTY**, то есть грунта, а не ствола: DT ставит корневой блок В неё и
  ствол на блок выше. В пробе мы передавали `y+1`, корень оказывался в воздухе — DT обрывал постройку.
* **JoCode — чистый base64**: префикс `2:` понимает только загрузчик `jo_codes/`, в команде он
  декодировался в лишние инструкции.

Проверка в живой игре стала честной: рядом с нашей посадкой тем же способом растим **ванильный дуб**
(контроль), а наше дерево дополнительно проверяем **настоящим путём игрока** — ставим саженец
`riftworlddt:sizo_sapling` и «удобряем» его новой командой **`/riftgrow x y z [n]`**, которая вызывает
`BonemealableBlock.performBonemeal`. Результат прогона: **120 блоков дерева (33 ветви, 86 листвы)**
и **87 блоков у саженца (81 листва)**.

Диагностика в моде выросла: `/riftdt` печатает связность каждого вида
(`diag=sizo[sp=1 fam=1 br=riftworlddt:sizo_branch brf=true lv=1 dyn=riftworlddt:sizo_leaves]` — валиден ли
вид, семья, каким блоком ставятся ветви, знает ли эта ветвь свою семью, валидны ли свойства листвы и
каким блоком ставятся листья), а `/riftdtat x y z` считает вокруг точки блоки аддона, блоки самого DT и
**любую** листву.

**7. Найден тихий баг в CI, из-за которого коралл не проверялся ни разу.** Функция `riftsea_field`
печатала строку журнала в stdout, а вызывалась через `$(...)` — в `RF` попадал многострочный текст.
Любое `$((RF + 6))` с таким значением даёт в bash `syntax error: operand expected`, и **bash молча
обрывает весь выполняемый составной блок** — то есть секция коралла внутри `if WITH_DT ... fi` не
выполнялась вообще, а отчёт выглядел целым. Теперь: `riftsea_field` отдаёт наружу только число, все
координаты сцен проходят через `asm()` (мусор → 0), секция коралла вынесена в функцию `dt_coral_probe()`
и вызывается явно. Проверено офлайн-прогоном скрипта с заглушками RCON/клиента: до фикса секция
обрывалась на первой строке, после — проходит целиком.

**7-бис. Коралл DT вырастает и ПОД водой.** После того как `primary_thickness` стал 1, а `jo_codes`
появились на всех радиусах, дерево выросло на суше (120 блоков, 86 листвы), но под водой всё равно
оставалось стволом без кроны: Dynamic Trees ставит листву только там, где **sky light** не ниже
`light_requirement`, а на глубине 50 блоков вода его съедает. У коралловых свойств листвы теперь
`light_requirement: 0`, и подводный коралл растёт целиком: **151 блок, 19 ветвей, 131 листва**.
Заодно:
* крона больше не чёрный куб — новые текстуры `coral_canopy_{pink,teal,violet}` с просветами
  (`cutout_mipped`), а сами листья и ствол подсвечивают воду (`light` 9 и 6);
* подводный **саженец проверять нельзя** — ванильная вода смывает его в том же тике, это нормальное
  поведение, а не баг аддона. Настоящий путь игрока (саженец + костная мука) проверяется на суше,
  под водой доказательство — рост от `settree`, уже с кроной;
* коралловые виды получили `signal_energy` 10 и `does_rot: false`: при 6.0 и включённой гнили DT
  обрезал ветви сразу после посадки.
* из счётчика ошибок клиента убран сетевой шум Mojang (`AuthenticationUnavailableException`,
  `SocketTimeoutException` при загрузке скина) — это недоступность серверов авторизации в раннере,
  пробы она не ломает, но раньше роняла зелёный прогон.
* **ствол рисовался клеткой missing-texture**: модель ветви аддона ссылалась на
  `riftworld:block/coral_stem_{pink,teal,violet}`, а таких текстур в jar не было (были только блоки
  мода). Добавлены рёбристые текстуры ствола; `coral_stem_*` блоки тоже переведены на них. Гейт
  клиента теперь падает не только на «missing model for variant», но и на `Missing textures in model`
  (`TEXWARN`), иначе такой WARN проходит мимо зелёного прогона;
* `/riftdtat` печатает `top=y:id` и `near=...` — самый верхний блок объёма и всё, что стоит вокруг
  помимо аддона: по кадрам было видно серый куб над кроной, а без этих полей не отличить камень
  генерации (`reef_stone`) от блока мода;
* витрина рыб перестала снимать пустую воду: рыба за три секунды успевала уплыть, и кадры `model_*`
  были пустыми. Теперь её прибивают к точке съёмки перед кадром, плоским видам (медуза, скат) дают
  три четверти вместо профиля, а проба падает, если в 5 блоках от камеры рыбы нет;
* кадры затопленной пещеры снимаются с ночным зрением — раньше `08_cave.jpg` был чёрным квадратом,
  и по нему нельзя было судить, как залиты полости.
* коралл DT теперь сажается на **расчищенную площадку** (±4 по горизонтали, +16 вверх). До этого он
  попадал в склон рифового холма: `/riftdtat` показывал `near=reef_stone=122`, ствол шёл сквозь породу,
  а над кроной висел серый куб. После расчистки крона выросла с 131 до **189 блоков листвы**;
* крона стала ажурной: просветов в текстуре ~42% (было ~25%, и мип-уровень на дистанции затягивал их),
  поэтому на кадрах она читается листвой, а не плитой;
* рыбы перестали «щёлкать» на развороте: 1.5°/тик у мирных и 2.6°/тик у хищников (было 2.4/4.2),
  у препятствия — 1.25× вместо 1.8×, корпус доворачивается на 0.8°/тик.
* кадры подводного коралла снимаются с 17–18 блоков, а к камере прорубается коридор воздуха
  (3×3×3 по 5 точкам отрезка): с близкой дистанции (7 блоков) крона радиусом ~7 занимала весь кадр,
  и было видно только стену листвы;
* `/riftdtat` печатает `col=` — колонку блоков 1×1 над точкой посадки (`air×3,rooty_elisar_soil,
  coral_branch×4,…`), чтобы по одному прогону было видно, что именно стоит над кроной.
* листва DT рисуется моделью `primitive_leaves` (`riftworld:coral_foliage_*`), а она оставалась на
  непрозрачной `coral_cap_*` — поэтому крона и выглядела плитой, хотя модель аддона уже ссылалась на
  ажурную `coral_canopy_*`. Теперь обе модели на одной текстуре.

**8. Кадры DT-дерева.** Камера стояла вне расчищенной площадки и упиралась в кирпичную стену островного
дома (на `15_dt_tree.jpg` была видна кладка). Теперь камера внутри площадки, добавлены `15b_dt_tree_top`
и `16d_dt_coral` — сам подводный «ствол» DT-коралла крупным планом. У столовых кораллов кромка плиты
больше не голая: по ней ставятся полипы (рога/анемоны), чтобы силуэт не читался как розовый куб.


## Сделано

### Часть 17 — «Живое море 2»: глубокое дно, затопленные пещеры, тропический риф, редкие хищники ✱новое✱

По ТЗ заказчика: «красивое море, на дне много пещер, само дно глубокое, в море и пещерах есть как добрые рыбы,
так и злые разные в пещерах — редкие; внизу должны быть всякие кораллы и т.п., очень красиво».
Перед работами снят аудит с числами — `reports/PLAN_sea_rev10.md`.

**1. Дно стало по-настоящему глубоким.** Низ измерения опущен на `min_y = -64` (было 0), высота мира 384.
Под кромкой дна теперь **45–70 блоков породы** вместо 10–18 — пещерам есть где жить. Дно: дюны, гребни,
жёлоба-ущелья (до −16) и **абиссальные впадины** (до −22, вода в них 60+ блоков). Песок/ил/галька
перемешаны мелкой рябью, а не крупными плитами.

**2. Пещеры теперь ЗАТОПЛЕНЫ (главный фикс).** Раньше вода решалась «по колонке»: первая же твёрдая
клетка навсегда выключала протечку, и **93% объёма пещер было сухим воздухом**, а вода стояла
вертикальными столбами (см. `reports/PLAN_sea_rev10.md`). Теперь полости заливаются водой по объёму,
а **воздушные карманы** задаются отдельным шумом у сводов — как настоящие ловушки воздуха в гротах.
Замер по живой игре: **83% воды / 17% воздуха**; полости держатся не ближе 6 блоков к кромке, поэтому
дно не превращается в решето (пробивается лишь в 18% мест + «синие дыры»). Внутри — светящиеся наросты,
друзы на потолках, илистые полы, три уровня ходов и залы.

**3. Тропический риф (9 новых блоков, 3 палитры).** Ветвистые/веерные/трубчатые/светящиеся кораллы
дополнены **актинией, кустом коралла, трубчатыми червями**, тремя **рифовыми шапками** (розовая,
бирюзовая, фиолетовая) и тремя декалями на дне (**морская звезда, морской ёж, ракушечная грядка**).
Сад переделан из «шахматки кубов» в **рифовые купола**: пики на сетке 13×13, высота спадает по параболе,
на вершине — своя жизнь по палитре. Все текстуры — процедурные 16×16 (`tools/rift/textures_sea.py`),
лут и ru/en названия сгенерированы (`tools/rift/gen_resources_sea.py`).

**4. Рыбы: добрые в море, злые и редкие в пещерах.** Было 7 видов, стало 11:
* мирные — серебристая стая, золотой диск, полосатая, **рыба-хирург**, медуза, **морская черепаха**, манта;
  все шарахаются от плывущего игрока;
* «злые и редкие» (только в затопленных пещерах, в темноте, не больше двух рядом, шанс 55% за тик) —
  удильщик, бледный угорь, **глубинный глот** (пасть с зубами и призрачная приманка, урон 7) и
  **жгучая медуза** (яд + сильное замедление). Рендеры — процедурные квады, без текстур и моделей.

**5. Атмосфера под водой** — клиентский `SeaAmbience`: планктон в толще воды, пузыри от дна и из устьев
пещер, искры у светящихся кораллов, взвесь ила над илистыми низинами. Ни одного пакета на сервер.

**6. Проверка (без неё ничего не выдаём).** В моду добавлена команда оператора **`/riftsea`** — она считает
по реальным блокам: кромку дна, толщину воды, глубочайшее дно, число колонок с полостями, объём воды и
воздуха в них, плотность рифа, растения и координаты затопленной пещеры. CI (`.github/workflows/sea-check.yml`)
собирает jar → поднимает Forge-сервер → **запускает настоящий клиент Minecraft под Xvfb + llvmpipe (без
видеокарты)** → гоняет пробы через `/riftsea` → снимает 17 кадров. Прогон `40111507167` — **все шаги зелёные**,
провалов проб 0, строк Exception/ERROR 0.

Отчёт и кадры: `reports/sea_rev10/`.

### Часть 16 — руда ярусов и валюта города ✱новое✱

В биом многоуровневых гор (**Висячие сады**, биом 07) вделана **АУРИТОВАЯ РУДА** — монетоносный камень:
прожилки змеятся лентами вдоль известняковых террас, прячась на глубине 2..6 под поверхностью каждой полки
(волно-шум с промывками — золотые вкрапления в боковых обрывах ярусов, издалека читаются как золотые прожилки).
Копается киркой уровня железа и выше (теги mineable/pickaxe + needs_iron_tool, дропает сама себя).

Из руды печка/домна выплавляет валюту города — **ГОРОДСКОЙ ЧЕРВОНЕЦ** (`elisar_ducat`, необычный лут):
золотая монета с фиолетовым гербом-сигилом (как на храмовой мозаике) и фрезерованным ободком.
Рецепты: плавка (200 тиков, опыт 1.0) и доменная плавка (100 тиков). Блок и монета — в творческой вкладке мода,
названия локализованы ru/en (Ауритовая руда / Aurite Ore, Городской червонец / City Ducat).

Скрин-проверка (живой сервер):
- `shot_aurite_terraces.jpg` — три яруса Висячих садов, золотые прожилки на всех обрывах;
- `shot_ducat_mint.jpg` — монетная мастерская: руда в рамке → червонец в рамке, печь, домна, сундук;
- `shot_aurite_closeup.jpg` — стена жил вплотную к лавке.

**Под капотом:** блок `aurite_ore` (MapColor.GOLD, прочность 3, звук камня), вена — `vnoise(x*0.33, z*0.33) > 0.80`
внутри столбца `c.garden` на глубине `top-2..top-6` с промывкой `hash(x,y,z) < 0.88`; текстуры — процедурные 16×16
(сиреневый камень + золотые вкрапления; монета — диск, ободок-фрезеровка, фиолетовый ромб-герб с глазом).

### Часть 15 — скрин-проверка новых фич + хотфикс свечи ✱новое✱

Отснято в живой игре (Forge 1.20.1-47.4.23, офлайн-сервер + Xvfb-клиент TestPlayer):

- `shot_mosaic_red.jpg` — храмовый двор: зажжённые ряды ритуальных свечей вокруг **красной горящей мозаики** (стадия 3: алые жилы по тёмно-алому полю, тёмное ядро `mosaic_core` в центре), золотые руны по бордюрам, четыре столпа.
- `shot_demon_gate.jpg` — **врата демонов**: арка из `demon_frame` с багровым полем портала внутри (воронка в покое рендерится красной материей — подвижность видна только в игре).
- `shot_paper_dragons.jpg` — стая **бумажных драконов** над прудом: белые ленты с чернильными полосами и алые метки на хвостах. Второй кадр, `shot_paper_dragon_single.jpg` — одиночный дракон крупным планом.

**Хотфикс p10 (важно!):** в модели `ritual_candle_lit.json` два квада имели поворот `angle: 90.0` — vanilla допускает только ±45/±22.5/0, модель не грузилась, и зажжённая свеча рисовалась пурпурно-чёрным шахматом. Лишние квады удалены (крест пламени и так давали два оставшихся). Артефакт перевыпущен как **riftworld-0.6.4-p10.jar** (sha256 — в `SHA256SUMS`); p9 считать устаревшим. Сервер-клиент после съёмки погашены, временные файлы зачищены.

### Часть 13 — биом 01 «Море бумажных драконов» ✱новое✱

Далёкий холодный сектор елисарского океана стала отдельным биомом: серебристое небо, молочная дымка, холодная
свинцовая вода. По волнам бродят подводные песчаные полки, то и дело выходящие из воды мокрыми **песчаниками**
(мёртвая трава, колючие заросли, высохшие стебли), на них — **обломки бортов** выброшенных бревен, а на подводных
грядах — морская трава и водоросли; изредка на мели выброшена **полутонувшая лодка**. Главное же — стаи **БУМАЖНЫХ
ДРАКОНОВ**: белые изрисованные бумажные ленты (с чернильными полосами и алая метка на хвосте) медленно извиваются
над волной, вместе с ними летают плоские бумажные змеи — они сухо шелестят бумагой и от любого удара ускользают
по ветру (даже удар нельзя усидеть — одним прикосновением улетает). Детерминировано: секторов моря — 4 из 10 на 1440-блочной сетке,
в диких островах море само отходит от этой зоны, ближайший сектор от города — далеко на востоке (не ближе 900).
Новое творческое яйцо: **яйцо призыва бумажного дракона**. Белый пепел-конфетти в воздухе (клочки бумаги).

**Под капотом:** песчаные полки считаются из двухоктавного шума на секторной сетке 1440, дракон — лёгкая
сущность с мягкими вейпоинтами (одна тикает на игрока), рендер — процедурные квады-ленты, совсем без моделей; спавн — раз в 2
секунды при игроке в биоме; биом — шестой в генерации измерения.

### Часть 14 — мозаика горит КРАСНЫМ (по твоей правке) ✱новое✱

Ритуал открытия портала перекрашен в багровое: плитки мозаики теперь глубокого тёмно-алого (вместо индиго), золотые
рога и сигилы остались; шкала вспышки плавно горит от багрового до бело-горячего: вспышка → алые искры по швам →
алое кольцо → **белгорячее ядро с бегущими по плитке алыми жилами-молниями** (стадия 3). Частицы самой волны
теперь **багровые споры + языки пламени**, а не синий энчантованный. И озеро света, что открывается в финале,
стало **жидким кровяным светом** (кроваво-красное с горячими прожилками, полупрозрачное).

### Часть 12 — жидкий клокочущий вихрь у демонических врат ✱новое✱

**Демонический телепорт перестал быть плоской заглушкой:** теперь внутри врата медленно ВРАЩАЕТСЯ багровая
воронка-маэльстром — скрученные кольца тлеющего красного, темнеющие к пульсирующему голодному ядру. Воронка рисуется чисто клиентским
рендер-эффектом, пакетов серверу — ноль. У всех 9 панелей рамы свой фазовый сдвиг, так что арка показывает одно
сплошное кольцующееся море. У предмета врата в инвентаре своя иконка-спираль.

**Прибытие в Элисар стало демоническим:** на точке переноса — сильный выброс багровых спор и душевного пламени,
гулкое сердцебиение и ~2.5 секунды ДУШНОЙ ТЬМЫ (эффект тьмы), пока глаза не привыкнут к храмовому зареву.
Отправление по-прежнему через рёв портала и крик скадла.

### Часть 11 — духи-стражи стен + склеп во всех храмах ✱новое✱

**НОВЫЙ БЛОК — «Спящий дух храма»** (в творческой вкладке, с лутом): резное слоново-костяное лицо, спящее в стенах.
Приносишь живого игрока ближе ~12 блоков — лицо ПРОСЫПАЕТСЯ: открываются янтарные светящиеся глаза, слышно глухое
бормотание долин душ, редко — шепчущее «слушаю...», над ним поднимаются медленные души. Уходишь — взгляд гаснет, и лицо
снова засыпает. Само-тикающий блок (без BlockEntity), записывается в состояние мира — проснётся от перезахода.
Установлен в ВЕЛИКОМ ХРАМЕ: 20 лиц в нефе (под нижними и между верхними арками), 2 на северной стене по бокам от
дорожки к апсиде, по 2 в восточной реликварии и тихой западной часовне; и в ОБЕИХ заросших руинах обычного мира
(два лица держат взор на демонических вратах до скончания).

**Склеп Великого Храма стал глубже:** теперь ШЕСТЬ саркофагов (было четыре), из северной стены глядят три спящих
лица, две новые свечные стойки горят у входа в зал реликвий с ядром запуска, паутина у мёртвых уголков, полуразбитые
плиты на полу.

### Часть 10 — «Храм полностью 2.0»: живая мозаика без остаточного мерцания, зажигаемые золотые руны, ВТОРАЯ заросшая руина в обычном мире ✱новое✱

**Волна мозаики доведена до полной красоты:**
- **Фикс «вечного мерцания»:** приподнятый пол ступени апсиды (мозаика вспыхивает на высоте core+1..2) никогда не угасал —
  задний угасающий фронт гасил только плоский ярус. Теперь угасание идёт по всем трём высотам, а после открытия
  моста-озера света делается финальный проход по всему святилищу — ни один квадрат не остаётся в вечной вспышке.
- **Золотые руны зажигаются волной:** по мере того как кольцо света ползёт по храму, золотой сигиловый инкруст
  на его пути вспыхивает тёплым ровным светом (новое свойство `lit`, своя тёплая текстура, уровень света 13) и
  так и остаётся гореть — дорожкой рун к апсиде и к мозаичной звезде.
- **Живое святилище после ритуала:** над озером света плавают золотые искры, чуть реже — огоньки душ; раз в ~6
  секунд по столбу света из окулуса купола струится сияние (полоса END_ROD), раз в ~35 секунд — тихий
  аметистовый перезвон. Храм не стоит: он дышит.

**Обычный мир: теперь ДВЕ заросшие руины.** Рядом с известной «сломанными-башнями» руиной появился её двойник-
ровесник — **руина с проломленным восточным флангом** (другая история гибели: фланг лопнул, барабаны колонн
выкатились через пролом, плющ забрал почти половину зала, мох глубже, крыша почти вся ушла): у неё другая сетка
разрушений, зигзагообразная дорожка рун (не прямая), зеркальный караул свечей (горит западная), другие провалы и
пятна кирпича. Демоническая рама с телепортом на месте. Какая из двух руин стоит на конкретном месте, выбирает хэш её координат —
на устойчивое от сохранения к сохранению детерминированное решение генератора.

### Часть 9 — разделение блоков ✓ + КАЧАЮЩИЕСЯ МОСТЫ (самособирающийся верёвочный мост) ✱новое✱

**П. 14 — разделение декора (закрыто полностью):** раньше алхимический набор / кухонный набор / охапки книг
ставились «поверх» хозяина и перезатирали нижнюю модель. Теперь все верхушки ставятся ОТДЕЛЬНЫМ блоком на
высоту ровно своего хозяина (обычный стол — одна клетка вверх, двухблочный алхимический стол — две), никаких
оверлеев больше нет. Перегенерированы castle.nbt (38413 блоков) и обе церкви (1170/1178). Заодно проведён аудит
остальных пунктов этой очереди: ковры соединяются сами (п. 9 — MergingCarpetBlock), честные хитбоксы табличек и
каминов (п. 12 — мастер-модели ModelKind), удлинённый тронный зал босса (п. 4) — всё это уже было сделано ещё в
прошлых партиях, переделывать не потребовалось.

**П. 13 — качающиеся мосты, полностью самособирающиеся:**
- **Крафт:** опоры моста (3 доски в столбик → 4 опоры) + верёвка (3 нити в столбик → 2 верёвки).
- **Сборка ровно как заказывал:** ставим опору «А», тянем верёвку от неё ко второй опоре «Б» (до 22 блоков,
  по высоте ±2, в направлении взгляда) — «В ДЛИНУ»; то же для второй пары опор рядом (ширина до 6 блоков);
  щёлкаем верёвкой ещё раз — **«В ШИРИНУ», и мост собирается сам**: провисшие доски с зазорами, верёвочные
  поручни, тяжевые канаты и тонкие подвески от поручня к доскам. Строить можно под ПРОИЗВОЛЬНЫМ углом —
  диагональные мосты поддерживаются.
- **КАЧАНИЕ:** палуба чувствует игрока: бег и прыжки раскачивают её из стороны в сторону (с пружинным
  затуханием), а при перегрузках доски скрипят. Физика ПОЛНОСТЬЮ клиентская — ни одного пакета на сервер,
  мир от качания не лагает.
- Пробитые доски: под досками лежат невидимые «ходилки» с честной коллизией — ковырнул блок из-под ног —
  в мосту видимая дыра, провалишься сквозь неё (мост боевой!).
- **Разборка:** сломал любую опору — весь мост снимается (кабель развязывается у напарницы, доски исчезают).
- Внутри: сервер хранит только пары опор + координаты деки (BlockEntity), а доски, кабель-катеноид и поручни
  рисует клиентский рендерер.

**П. 11 — босс чуть сложнее (финальный штрих к нему):** у Морграта 280 → **340 здоровья**, урон косы 14 → 16,
а под 30% HP включится **ЯРОСТЬ**: рёв, языки пламени душ, +15% к скорости ходьбы и ещё короче паузы между ударами
(во второй фазе ярости — быстрее всего). Ярость сохраняется при перезаходе в мир.

**П. 10 — аудит комбо-анимаций:** уже сделано прошлыми партиями и проверено в этой: три шага комбо для косы
Морграта («Косой мах» / «Рубящий удар» / «Пепельная жатва») и серпа стражей («Рассечение» / «Крюк» /
«Крестовый разрез»), чередуются сами при заряженных кликах, у каждого шага свои кейфреймы от первого лица,
свои позы рук от третьего и свой эффект по площади (сервер контролирует очерёдность и кулдауны).

**Скрытый крит-фикс:** регистрация блоков храма (`TempleBlocks`) НИКОГДА не класс-грузилась при старте мода —
класс мог подтянуться поздно (после заморозки реестра) и уронить сервер. Теперь и TempleBlocks, и новые
BridgeBlocks принудительно инициализируются на старте.

### Часть 8 — биом 07 «Висячие сады»

(п. 8, третий биом; ТЗ: верх — на высоте островов, низ касается океана; многоуровневые горы с водопадами и горячими
источниками, очень много растений, почти джунгли, деревья очень маленькие, биом небольшой, водопады в общее море,
из не-природы только редкие мосты):

- **Известняковые террасы:** один небольшой остров-гора: нижняя полка стоит у самой воды, верхняя — на высоте диких
  островов; рельеф поделён на горизонтальные полки с расчётными 5-блочными скалами (мягкий 1-блочный наклонный переход,
  формула-террасировка поверх шумного профиля) — силуэт точно как на референсе (белесые карнизы, зелёные полки).
- **Водопады:** с карнизов проливаются и в общее море, и с полки на полку — пруды проливаются через губу террасы, а в
  серых скалах сами бьют родники; всё срывается падающими водяными столбами в море Элисара.
- **Террасовые пруды и горячие источники:** бирюзовые ванны на полках (у прудов — травертиновая бледная кромка, у трети
  — тёплое свечение в глубине: на дне спрятан тёплый фонарь — «геотермальная» вода).
- **Почти джунгли:** густая трава (до 40% клеток), брызги цветов всех сортов (белые полевые + три фиолетовых), ползучие
  кусты, моховые кляксы — и **свисающие занавесы-лианы** с каждой губы скалы, как на картинке.
- **Деревья очень маленькие** (ТЗ): 18–26 мини-деревьев 4–6 блоков — круглые амбра-пушистики и редкие стройные сизо;
  биом сам небольшой (радиус острова 30–44).
- **Из не-природы только редкие мосты:** один провисающий дощатый мост через ущелье террасы (с провисом, опорами и
  ступеньками — переиспользована механика городских мостов), и больше ничего рукотворного.
- Своё небо-аква, кремовый туман, бирюзовая вода (биом-тонировка травы/листвы работает и здесь), споры-пыльца в воздухе.
- Редкость: ~одна садовая гора на 960-блочном секторе сетки, ближайшая к городу — примерно в 1000+ блоках (рай за морем,
  как и положено); не пересекается с садом сизо/фиолетовыми холмами/руинами/пеплом.

### Часть 7 — Храм полностью: новые блоки, демонический телепорт, заросший храм в обычном мире, живая мозаика

**НОВЫЕ БЛОКИ (5 шт., с текстурами/моделями/лутом, в творческой вкладке):**
- **Треснутый храмовый кирпич** и **заросший плющом храмовый кирпич** — костяк руин.
- **Рунная позолота** — золотая сигиловая вставка (пол/алтарь) — ей обшит центральный проход и рама святилища Великого Храма.
- **Демоническая каменная рама** — чёрный базальт-кирпич с тлеющими багровыми прожилками (слабо светится).
- **Демонический телепорт** — клокочущая багровая панель: идёшь насквозь — и тебя перебрасывает Разломом к Великому Храму парящего города. Звуки портала/скалка, багровые споры и пламя душ.

**Заросший храм в обычном мире:** редкая руина (в среднем одна на ~960×960 блоков, только на ровной суше — без воды и скал) — тот самый храм другой эпохи: сломанные башни-обрубки, плющ и трещины по каждому третьему кирпичу, мох пьёт пол, руны дорожкой к апсиде... а в апсиде РЫЧИТ демонская рама 5×6 с багровыми створками телепорта — красивая, заросшая и жуткая. Найти можно блужданием: генератор сам ставит её в обычном мире (vanilla structure JSON, `/locate structure riftworld:overgrown_temple`).

**Живая мозаика ВЕЛИКОГО ХРАМА (обновление ритуала):** зажигаем все 8 ритуальных свечей, встаём на мозаику — и когда заряд доходит до вспышки, **светящаяся мозаика расползается кольцами по ВСЕМУ полу храма**: волна идёт от ядра стену к стене (ступень апсиды тоже), фронт волны горит ярко, позади свет оседает в тёплое ровное свечение, между кольцами гудят аметисты и летят рунические частицы. Пройдя весь храм, в центре остаётся озеро жидкого света с рунным островком — мост домой (в обычный мир, к спавну): круг замкнулся — демонический телепорт ведёт в Элисар, мост возвращает обратно.

**Прочее в этой части:**
- Великий Храм в городе обновлён: золотые рунные вставки по нефу и рама святилища (не затираются волной — светятся в готовой мозаике отдельным орнаментом).
- Фикс Части 3: мост-к-миру раньше не телепортировал (блок ядра стирал свой собственный block entity) — ядро теперь остаётся рунным островком в озере света и ведёт телепорт.

### Часть 6 — биом 05 «Роща Сизо» + обновление биома 04
**Биом 05 «Роща Сизо»** (п. 8, второй биом; ТЗ: уникальный зелёный оттенок ≠ обычной траве, фиолетовые цветы, красивые деревья, БЕЗ тропинок, красивые камни и мох, редко храм с референса — и больше никаких структур):

- **Священные рощи из ГИГАНТСКИХ сизо** — новый тип дерева: двойной ствол 2×2, крест горизонтальных ветвей, 3 яруса плоских дисков-крон + маленькая макушка, рваные края и свисающая бахрома листвы — силуэт как на референсе. 12–15 великанов на рощу, с разбегом ≥ 9 блоков.
- **Серебристо-мятная земля:** уникальный оттенок травы (#9CC2B2 — силки-минт с референса, НЕ обычная трава), моховые кляксы по полу, белесо-мятные небо и рассветный туман, парящие светящиеся споры.
- **Новый движок биом-тонировки блоков:** элисарская трава/листва/высокая трава/цветы теперь умножаются на biome grass/foliage color (BlockColors). Бонус от этого движка: деревья в фиолетовых холмах стали лиловыми (как на референсе 04), в городе — мягко-зелёными, в пепельных — серыми.
- **Фиолетовые цветы:** те же 3 сорта из степи дрейфуют прожилками среди стволов (+ белые полевые вкрапления). Тропинок нет по ТЗ — только мох, валуны, цветы и великаны.
- **Красивые камни и мох:** 8–12 моховых валунов — процедурные эллипсоиды элисарского камня, на треть вросшие в землю, с жёлто-зелёной моховой «шапкой» сверху (как на референсе).
- **Янтарные столбы-ориентиры** (0–3 на рощу): башенка из храмовых колонн с золотым кольцом у вершины и плитой.
- **Редкий разрушенный храм** (~3 рощи из 5): одинокая бледная колоннада-руина с заднего плана референса — подиум 17×13, боковые колоннады (обрубки колонн, позолоченные капители, поваленные барабаны), полуобрушенный архитрав, апсида-арка с пробоинами и выжившим золотым коньком, алтарный блок, щебень, мох, паутина. Стоит на подровнянной террасе; деревья и валуны уступают ей место. Других структур в биоме нет — роща молчит.
- **Регионы:** отдельная сетка 1040×1040 (со сдвигом от степной), ~50% подходящих секторов, ближайшая роща — примерно в 735 блоках от центра; весь биом — один большой остров-хаб, дикие островки внутри него вытеснены, степи/руины/пепельные земли не накладываются.

**Обновление биома 04 «Фиолетовые холмы»** (подгонка под референс 04_violet_hills.png):
- **Церкви получили золотые луковичные купола с крестами** (и соломенно-палевый кровель вместо синей черепицы) — силуэт как на картинке; в заброшенном варианте купол обрушен, крест сорван.
- **Лавандовые поля-ковры:** плотные волнистые посадочные ряды (до ~70% покрытия в дрейфах: фиолет/сирень/бледная = 58/28/14), кромка-полосы и дикие луга между ними.
- **Розовый закат:** небо и туман смещены в персиково-розовый (по референсу), над лугами плывут лепестки.

### Часть 5 — биом 04 «Фиолетовые холмы» (п. 8, первый биом)
Новый биом в диком архипелаге Элисара (за городским кольцом, ~45% подходящих секторов 880×880; ближайший регион — в ~620 блоках от центра, находится полётом/блужданием по островам).

- **Большие луга и плавные холмы:** в центре региона — большой луговой остров с мягким рельефом (без острых курганов), вокруг — обычные дикие островки, всё это над глубоким океаном из Части 4.
- **Фиолетовая картинка:** отдельный biome JSON — сиреневая трава и листва, лавандовое небо, кремовый туман Элисара сохранён.
- **3 типа цветов, чуть отличаются:** фиалколокольник (глубокий фиолет), сиренец (светлая сирень), бледная лаванда (почти белая) — растут пятнами-дрейфами по шуму, собираются ножницами, у каждого свои имя/текстура/лут.
- **Редкие деревья** (4–7 на остров, сизо/амбра, не у церквей/тропинки/реки), густая высокая трава.
- **Редкие церкви — ровно 2 на биом, двух вариантов:**
  - **действующая** — целая: ковровая дорожка, скамьи, горящие свечи, лекторий, золотая чаша, колокольчик над коньком;
  - **заброшенная** — та же церковь, но: провал крыши, обитый карниз, мох, паутина, щебень, потухшие свечи (и колокол пропал).
  Обе генерируются одним генератором (`gen_church.py`) из элисарского кирпича, булыжника и синей черепицы (в тон холмов).
- **Тропинка между церквями** — изношенная земляная дорожка с плавным изгибом от двери к двери (трава «ползёт обратно» на осевую линию).
- **Редкие реки с мостами:** через остров идёт река (хорда через весь луг), на пересечении с тропинкой — автоматический дощатый брод-мост; на срезах острова река срывается водопадами в океан.
- Бонус-фикс: убран топпер «фолиант на цепи» поверх лекториев в храме/церкви — он затирал сам лекторий (баг ещё с замка).

## Сделано ранее

### Часть 4 — океан, течения, морская дымка, перевёрнутая башня (п. 5, 6)
Всё — **только в измерении Элисар** (в обычном мире ничего из этого нет).

- **Океан стал настоящим:** вместо 1-блочной плоской лужи — глубокое море на **42–50 блоков** (проверено замером: средняя глубина 45.9). Дно — песчаные дюны с двойным шумом высот, под ними камень. Водопады с островов теперь срываются в открытую воду.
- **Вода с течением («эпичная»):** новый класс жидкости — вся вода Элисара дрейфует: большой медленный **круговорот** вокруг архипелага + лёгкая блуждающая волна. Течение чувствуется при плавании, на лодке и тянет дроп. При погружении вода темнеет и «глушится»: туман под водой зависит от ГЛУБИНЫ камеры (на гребне светло-голубой и дальний, к дну — тёмный и плотный).
- **Лёгкий оптимизированный туман над водой** (по ТЗ атмосферы, аппаратно-бесплатный — ивентами, без фроксельных шейдеров): тёплая молочная дымка держится у гребня волн и тает на высоте ~26 блоков над морем; цвет — тёплый крем из палитры ТЗ (`0.965/0.945/0.885`). Из-за дымки горизонт у самой воды растворяется в белизне — как требует §2.1.3 ТЗ.
- **Перевёрнутая башня превращена в ЦЕЛУЮ структуру** (была пустая скульптура-оболочка). Одиноко висит над океаном к западу от главного острова; вход — люк в разорванной корневой кроне на крыше:
  - центральный колодец со **сквозной лестницей** через всю башню (люки в каждой площадке — проверено послойно, лестница непрерывна 23→85);
  - **три площадки** шахты с фонарями, сундуками, золотом, подсвечниками;
  - **перевёрнутая палуба-бельведер** (круглый зал на месте крепостной короны) со скамьёй, кафедрой, сундуком и подсвечник — сверху карнизы и перевёрнутые зубцы;
  - в самом низу — заострённая **сокровищница-спайк**: второй лестничный колодец с юга, сундук и золотая кладь среди свечей;
  - освещение своими элисарскими фонарями, световые прорези-бойницы в шахту.


### Часть 3 — Великий Храм Перехода (п. 3)
- **Лаборатория удалена.** На её площадке (63×70, главный остров) теперь стоит огромный храм в слоновой кости и золоте.
- **10 новых блоков:** храмовый кирпич (+ступени/плиты), храмовое золото, колонна, пол, ритуальная мозаика (4 стадии свечения), Сигил Перехода (ядро), ритуальная свеча (зажигается зажигалкой/факелом/огненным зарядом, светит 14), «жидкий свет» (полупрозрачный мост, свет 15).
- **Архитектура:** две башни-шпиля по 40 блоков у портала, крытая паперть с фронтоном и золотым карнизом, неф с двумя рядами витражных стрельчатых окон (2 яруса), колоннады с золотыми капителями, фонарь-башня над средокрестием со шпилем, высокая апсида с алтарём и розой, две боковые капеллы (ризница с золотом и фолиантом на цепи; тихая капелла со скамьями и гобеленом).
- **Ритуал (как в ТЗ):** в святилище мозаичный круг 5×5 и 8 незажжённых ритуальных свечей. Игрок встаёт на мозаику → зажигает все свечи → мозаика постепенно загорается сильнее (3 стадии, частицы рун, нарастающие звуки маяка) → вспышка грома → пол **резко становится мостом из жидкого света между двумя измерениями**. Шаг в свет = возвращение в обычный мир (спавн). Если ритуал прерван — свечение гаснет, начинай заново.
- **Крипта** под храмом: саркофаги, подсвечники и спасённое ядро запуска — механика полёта (LaunchCore) работает, проверена привязка Flight → новый сюжет `temple_great`.
- Структура: 23 962 блока, генератор `tools/rift/gen_temple.py`, plan.json города обновлён.
- Git: см. последний коммит.

### Часть 1 — модели мобов, босс, комбо (п. 1, 4, 10, 11)
- Босс Морграт, стражи, коса и серп перестроены в чистом майнкрафт-стиле (кубоиды, чёткий силуэт, без «кругов»). Стилистика наша: тёмно-алый доспех, рогатый шлем.
- Зал босса увеличен (+8 блоков в длину, свечи/галереи/сокеты переставлены).
- Босс усложнён: HP 280, больше урона/брони, ускоренные перезарядки атак во 2-й фазе, чаще комбо.
- Комбо-удары у игрока с оружием босса/стражей (ЛКМ-цепочка из 3 разных атак): у косы — дуга по области → рубящий удар → огненное кольцо «Пепельная жатва»; у серпа свои три удара. Свои анимации от 1-го и 3-го лица (двуручная стойка).
- Исправлен краш клиента с кастомными позами рук (Forge switchmap).
- Git: `848ee7e`, `2ad9d96` — jar `riftworld-0.6.2-p1.jar` (история).

### Часть 2 — блоки: оптимизация, хитбоксы, ковры, разделение (п. 2, 9, 12, 14)
- **Хитбоксы:** у всех многоблочных моделей клетки-«части» больше не полный куб, а реальная форма модели. У картин/гобелена/табличек хитбокс стал плоским; проходимые декорации не блокируют движение.
- **Ковры:** `castle_carpet` (багровая дорожка) сливается: одиночный — с золотой бахромой по краям; 2х2 и больше — бахрома прячется внутри, выглядит как один огромный ковёр.
- **Разделение блоков:** алхим. стол → скамья + «Алхимическая посуда»; кафедра → лекторий + «Фолиант на цепи»; кухонный прилавок → прилавок + «Кухонная утварь». Замок и город ставят пары автоматически.
- **Оптимизация (2 волны):** глобально облегчена геометрия (цилиндры/торы/стержни), убраны невидимые скосы, дешёвые свечи/тарелки/кубки/цепи/колёса. Главные числа: пиршественный стол 1829→1123 граней, люстра 1247→797, повозка 1503→1087, люстра замковая, посуда −35%; алхимия-стол 122КБ→12КБ obj.
- Git: `2ad9d96`, `49a4bfe`.

## План дальше (порядок подтверждён пользователем)
1. ✅ Части 1–2.
2. ✅ **Огромный храм** вместо лаборатории (Часть 3).
3. ✅ **Океан + течения + морская дымка + перевёрнутая башня** — только в Элисаре (Часть 4).
4. **Биомы** по 1–2 за сообщение, максимальный реализм: 04 (луга/церкви/мосты), 05 (роща Сизо), 07 (водопадные сады).
5. Бумажный дракон-оригами + его морская арена.

Видео и фото не присылаю (по запросу) — только мод и этот отчёт.

# Часть 17 — Один дракон и Тайная обитель в тумане (рев. 5, p12)

Пользователь: «бумажное море больше не биом, дракон только один; вместо моря — маленький таинственный биом с туманом/столбами/руиной; новые частичные блоки (ступени, сломанные); дракон — реалистичный, с анимациями». Проверено согласно: «вижу-делаю».

## 17.1 Бумажное море убрано
- Биом `paper_sea` удалён из генерации целиком (json, регион-слот в ElisarChunkGenerator, исключения в WildIslands, флакс-эффект PaperSeaFx). Паутинно-бумажной «пелены» в море больше нет: обычный океан Элисара.

## 17.2 Один бумажный дракон
- **PaperDragonKeeper** (серверный сторож): в измерении Элисара никогда не бывает больше одного дракона. Каждые 5 с сверяет счёт; дубли безжалостно стирает; если дракона нет — спавнит нового над окантовкой ближайшего к игроку прибрежного острова с вспышкой белого пепла (white_ash, 40 частиц). Респауна по смерти нет — пока дракон жив, он один на мир.
- **ИИ без Goal-системы (ручной штурман):**
  - **Орбита** вокруг выбранного обычного прибрежного острова (не kind-4): радиус 18–23, скорость умеренная, высота +13 над островом ± медленное покачивание, периодическая смена направления облёта (S-идёт).
  - **Транзит** на новый остров: снижается почти к воде (+4.5 над поверхностью) — над морем видна его S-змейка.
  - **Удар/испуг** (любой щелчок по нему): режим «отдрёгивания» 12 с — удвоенная скорость прочь, затем сам возвращается к орбите. Погибнуть не может (HP lock).
- **`islandForce` обрублен**: никакого притяжения к островкам kind-4 — он обитатель обычных берегов.

## 17.3 Тайная обитель (Mist Keep) — новый биом-слот
- Кодек: новый слот `mist`; редкость региона SUPER=720, p≈30%, R 26–38.
- **Рельеф:** центральный скальный выступ (crag) выходит из воды, с краевиной из «зубцов» джиттера; вокруг — кольцо одиноких столбов-останцев до 13 блоков над водой (валунами встают из тумана). Вокруг центральной скалы — плоский цоколь-аппона меж уровнем воды и руиной.
- **Дрессинг (структура):** ротонда-руина из 12 пролётов: столпы разной высоты (часть снесена полностью), арочные диагонали-«рёбра» между вершинами (≈45% пролётов провисли/упали), со остриёв свисают оборванные звенья цепей. Пол — истёртый диск под нижней кромкой воды, по спирали от берега уходит «винтовая» лестница из новых ступеней (30% ступеней выпало) — можно обойти руину под водой.
- **Постамент с клеткой:** в центре на постаменте подвешена кованая клетка-фонарь (`cage_lantern`) — единственный источник тёплого света в тумане.
- Туман биома: плотная белая дымка (fog от конфига биома).

## 17.4 Новые блоки (6)
`keep_stone`, `keep_stone_cracked`, `keep_stone_mossy`, `keep_stone_stairs`, `keep_stone_slab`, `cage_lantern`.
- Текстуры: серый камень с «бисерными» швами кладки; потрескавшийся — прожилки сколов; замшелый — патерны мха в швах. Клетка — кованая рамка с прутьями и тёплым ядром, свет 13.
- Частичные блоки (ступени/плиты) — полноценные vanilla-варианты с износом (падшие пролёты/ступени «рвут» ряды).

## 17.5 Рендер дракона — модульное оригами
- **15 гранёных модулей-пирамид** вдоль спины (без единого «куба-полена»): модуль — закрытая оригами-пирамида с личным наклоном/углом; между модулями живой шаг S-волны `sin(t·0.10 − i·0.52)`.
- **Спинные складки-гребни** (standing fins) на каждом сегменте 1..12 — тот самый «ежик» бумажных граней по хребту.
- **Жабья рогатая голова:** морда-клин, верхние рожки-закрылки, провисающая нижняя челюсть (качается от взмаха), тонкие усы с чёрными чернильными концами, чернильные глаза-точки.
- **2 пары ног** с веером «гребком» и тремя когтями каждая; закреплены на сегментах 3 и 8.
- **Алая лента-метка** на конце хвоста (D22E28) — фирменный «хвост с сургучом».
- **Крен в повороте (bank):** roll = f(скорость поворота, yaw-delta) — дракон закладывает вираж.
- **Фальш-свет:** каждая грань освещается вручную N·L (мягкий верхний свет + заполняющий), обратные стороны двусторонних граней затемняются — бумага читается объёмно даже на плоских треугольниках, без зависимости от шейдеров освещения ваниллы.
- Размер хитбокса 1.6×0.9, регистрация трекинга 16.

## 17.6 Багфиксы этой поставки
- **Краш сервера на спавне дракона** (NPE `way.subtract` в режиме flee без вейпоинта) — штурман теперь переназначает вейпоинт при `way==null` в любом режиме + защита от null до курса.
- Удалён конфликт второго биом-слота (PaperSea-ветки) из WildIslands.

## Проверки p12
- Сборка: gradle build — 0 ошибок, jar 6 348 898 байт → `release/riftworld-0.6.4-p12.jar` (sha256 в SHA256SUMS).
- Запуск: сервер+клиент (видео-мост Xvfb), загрузка мира, регистрации биома/блоков/сущности — без ошибок; eдинственный pre-existing warning: старая OBJ-модель alchemy_table_off (не из этой поставки, в работе).
- Скриншоты мок-сцены (плоский мир, ручная стройка атмосферы обители): `shot_mistkeep_scene.jpg` (герой: дракон над руиной), `shot_dragon_closeup.jpg` (дракон среди арок), `shot_keep_detail.jpg` (текстуры new-блоков близко: бисер швов/мох). Реальная генерация биома — через значение `mist` самого региона (SUPER=720): искать обитель по участку океана с густым туманом.

## 17.7 Финальный прогон поставки (10.10)
- Починен **pre-existing** глюк загрузки модели `alchemy_table_off`: OBJ указывал на mtl с одним материалом из 16 — перенаправлен на `alchemy_set.mtl` + туда добавлен недостающий материал `c_dark`. Клиент теперь поднимается **без единой модельной ERROR-строки** (проверено логом).
- Полная чистовая проверка «мир с модом грузится»: сервер «Done» за 8.4 с, клиент входит в мир, дракон спавнится/живёт (HP 20, без исключений), руин-обитель на месте.
- GitHub: весь проект отправлен в `standimaoff-oss/riftworld`, коммит rev5 (`5986a86`, 2269 файлов): дракон-одиночка + Mist Keep + все ресурсы + инструменты.
- jar `riftworld-0.6.4-p12.jar` пересобран с mtl-фиксом (sha256 в SHA256SUMS).

# Часть 20 — Рев 14: биомы ПО РЕФЕРЕНСАМ, итерация 1 (Висячие сады + Роща Сизо)

Референсы лежат в репозитории: `reports/refs_rev4/07_waterfall_gardens.png` и
`reports/refs_rev4/05_biome_sizo_grove.png`. Задача — «максимально точно как на фото»,
поэтому биомы переделываются по кадрам, а не по описанию.

## 20.1 Что было не так

* **Висячие сады** были обжиты человеком: висячие дощатые мосты с цепями, фонари в горячих
  источниках, настилы. На референсе — только природа: известняк, вода, плющ, трава, дубы.
  Владелец: «в waterfall garden нету лестниц как на референсе и ничего созданного человеком».
* Палитра не совпадала: полки были кремово-бежевые (палитра города), трава — бледная, деревья —
  белые сизо/амбра. На фотографии полки **ярко-зелёные**, обрывы увиты плющом, деревья —
  обычные дубы с бурой корой и зелёной кроной.
* Водопадов почти не было: струя появлялась только там, где рядом случайно оказывалась
  выпуклость рельефа, поэтому биом на кадрах стоял сухой.
* В роще структуры были случайны по частоте: тележка/памятник/столбы не имели заданных долей.

## 20.2 Что сделано

**Своя палитра садов (5 новых блоков + текстуры).** `garden_grass` (ярко-зелёная трава с
рваной кромкой), `garden_leaves` (зелёная листва), `garden_log` (бурая кора + спил с кольцами),
`garden_limestone` и `garden_limestone_mossy` (светлый известняк горизонтальными пластами, у
подножия — мшистый). Текстуры процедурные: `tools/rift/textures_garden.py`.

**Рельеф как на фото.** Полки по 5 блоков, между ними почти вертикальные стены из известняка,
под травой — слой земли (раньше трава была «наклеена» на кору-крем). Пруды стали чаще
(порог шума 0.685 → 0.55) и крупнее — на референсе вода стоит на каждой полке.

**Водопады по-настоящему.** Каждый регион заранее выбирает 5–8 водопадов шириной 2–4 блока
(`WaterfallGardens.Fall`); струя ставится там, где кромка полки действительно выше соседа, и
льётся от полки до самой воды. Плюс общий «feed»-шум ослаблен, чтобы узкие струи тоже лились.

**Ничего рукотворного.** Убраны мосты, настилы, фонари в источниках. Гейт CI
`riftbiome gardens` теперь **падает**, если в биоме найдутся доски или фонари.

**Роща Сизо — структуры по заданным долям** (владелец назвал точные частоты):
* тележка из тёмного дерева — **1/3** биомов (корпус, борта, два бревна-колеса, горка груза,
  оглобля);
* памятник — **1/7** биомов (каменный постамент 3×3, янтарная вставка, деревянная «пагода» с
  уступами и висящей цепью);
* янтарные столбы — **1..2 пары** в каждом биоме (раньше одиночные, 0..3);
* разрушенный храм — тоже **1/7** (был 0.62, то есть почти всегда).

## 20.3 Как это проверяется

Новая команда `/riftbiome gardens|sizo` находит ближайший регион и печатает одной строкой:
`at=`, `r=`, `top=`, `water=`, `garden_grass=`, `garden_leaves=`, `garden_logs=`, `ivy=`,
`planks=`, `lantern=`, `blocks=`. CI-секция «биомы по референсам» ставит 7 камер
(общий план садов, террасы, стены, пруды, роща, стволы, крона) и проверяет:
зелёной травы ≥ 400 блоков, воды ≥ 300, плюща ≥ 120, листвы дубов ≥ 200,
**досок и фонарей ровно 0**.

Кадры каждого прогона автоматически публикуются в `reports/iteration-N/shots/` этой же ветки
(workflow-шаг «Publish screenshots to reports/iteration-N»), туда же кладётся jar прогона —
на них можно давать прямые ссылки.


# Часть 18 — Рев 6, партия 1: крит-фиксы из твоего лога + размеры (п. 7, 8, 18, 20, 22)

Лог игрока (tl-logger…txt) показал настоящую причину боли и её закрыли первой:

## 18.1 Вылеты (п. 20) + «дракона нет» (п. 7)
- **Краш закреплён точкой:** `PaperDragonKeeper` рвался `ArrayIndexOutOfBoundsException` внутри fastutil-итератора списка игроков во время автосохранения — игра валилась сервер-тиком. Именно поэтому (а) мир вылетал, (б) сторож падал ДО спавна → дракона не существовало.
- **Лечение:** весь тик обёрнут в failsafe (skip + предупреждение в лог первые 8 раз, без падающего мира), все переборы делаются по **снимкам** коллекций (entity-список, players). Плюс найден и зачинён скрытый баг дистанции: `hypot(x−cx, x−cz)` → `hypot(x−cx, z−cz)` (дракон иногда всплывал не у того острова).
- Проверено: сервер/клиент подняты, вход в мир, дракон жив (HP 20), исключений 0.

## 18.2 Недостающие ресурсы из твоего лога
- `keep_cage_lantern_hanging` — не существовала модель (клетка «висит» пустышкой). Добавлена: корпус клетки + 2 звена цепи сверху до потолка.
- Отсутствующие текстуры `block/obj/e_wood`, `block/obj/m_e_bone` (падала частица у 20+ моделей мебели) — добавлены алиасы откановских.
- Результат: в логе клиента **0 строк** «Unable to load model / Missing textures».

## 18.3 Ковры соединяются (п. 8)
- Модель `castle_carpet` была единой — бахрома не пряталась. Переведено на **multipart**: базовое полотно всегда, бахрома отдельными полосками по каждой стороне, рисуется только на «открытых» сторонах (`north/east/south/west=false` → полоска стоит). Любые ковы 2×2+ теперь графически сливаются в один с бахромой по периметру.

## 18.4 Биомы крупнее (п. 18) и город компактнее (п. 22)
- Радиусы биомов подняты: Mist Keep 26–38 → **42–63**; Фиолетовые луга 54–66 → **76–94**; Сизо-роща 52–72 → **74–102**; Висячие сады 30–44 → **46–66**. Обычные крошечные островки поредели (less: малым 2–5 → 1–3, островетов 3–8 → 2–5, средние стали крупнее 17–30 → 20–36).
- **Главный город −15%**: схема (остров R 90→76.5, глубина, все дороги/пропсы/плоты/площади на главном острове) сжата единым коэффициентом 0.85 — без клиппинга, улочки плотнее.

Проверки: сборка чистая; сервер «Done» 8.7 s; клиент поднялся, ошибок моделей 0. Github: коммит рев6-партия1 в `standimaoff-oss/riftworld`, релиз `v0.6.4-p13` (jar-ассет).

# Часть 19 — Рев 6, партия 2: храм с нуля красивее + заброшенный зарастает (п. 2 частично, «фото храма»)

## 19.1 Великий Храм Перехода — второй дизайн-проход (больше/красивее)
- **Удвоенная колоннада портика**: второй ряд золото-кованых колонн, золотая антаблюдэт-полоса поперёк проёма — силуэт портика стал «каменным веером» с двойным ритмом.
- **Пинакли** по углам обеих звонниц (кирпичные свечи 5 блоков + золотые искры на вершинах) — башни заострились, профиль готический.
- **Ребристый купол-воротник** вокруг фонаря средокрестия (4 кольца из навитых лестниц, радиусы 9→6).
- **Золотые раскреповки-муллионы** между ярусами витражей по боковым стенам (густой ритм вместо гладкой кладки).
- **Висячие элисарские фонари** под карнизом нефа каждые 8 блоков — тёплые пятна света по контуру.
- **Трёхполосная мозаичная ковровая дорожка** центрального придела материализована в темный ритуальный круг.
- Итог шаблона: **24 307 блоков** (было 23 962), палитра 39. gen_temple.py обновлён, структура переписана.

## 19.2 Заброшенный храм в обычном мире (заросший) — растительности густо
- Зарегистрированная ранее `overgrown_temple` получила второй посевной проход, теперь внутри/снаружи действительно залесено:
  - плотные **ковры мха** пятнами (26 пятен, ~75% плотности),
  - **гирлянды вин** по стенам (внешние 70%, внутренние промежутки 50%),
  - **кроновые шапки листвы** на обломках крыши/стен (14 ореолов),
  - **подлесок**: азалии, большие папоротники, папоротники, осока, сухой куст (18 выбоев).
- Шаблон вырос 1503 блока, палитра 28.

## 19.3 Визуальные пруфы (мок-постановки на плоском мире)
- `shot_temple_rev2.jpg` — фасад на сумерках (звонницы-пинакли светятся витражами),
- `shot_temple_rev2_day.jpg` — дневной фасад,
- `shot_temple_interior.jpg` — неф с мозаичным сьём ритуальной дорожке,
- `shot_overgrown_temple.jpg` — заросина: плющ-гарды, листва на обломках, мох пола.

# Часть 20 — Рев 6, партия 3: ХРАМ С НУЛЯ (V2) + пойман краш обычного мира (п. 2, 20 — продолжение)

## 20.1 Великий Храм перехода снесён старый и поставлен НОВЫЙ (V2, с нуля)
Старый шаблон удалён архитектурно (gen-скрипт выброшен) вместо — `tools/rift/gen_temple_v2.py`:
- **Размер 71×85×78, 46 493 блоков** (почти ×2 плотность по сравнению со старым), плит 71×85 в горожанском плане.
- **ГЕКСАСТИЛЬНЫЙ портик**: 6 фронтальных колонн в три глубины (новая 3D-колонна!), антаблемент трибяс (архитав + золотой фриз + карниз).
- **Две башни со ярусными выступами** (setback bands), парные арки звонниц, пинакли по углам, шатёр-пирамидка + золотой вершин; внешки прорезаны пилястрами по ярусам.
- **НОВЫЕ БЛОКИ**:
  - `temple_grand_column` — 3D-модель: база-соколь, ствол с 4 вылетающими канелюр-ребрами, cальная капитель (9 кубо-элементов, осьная ротация);
  - `temple_rose_window` — светящаяся круглая роза-витраж (золотой крест + цветные сектора, свет 11).
- **Боковые фасады**: пилястры-полуколонны с ритмом, розы-окна между ними, двухъярусные ланцеты (подпрофиль + надпрофиль), карнизная строчка.
- **Апсида-SEVET** с высоким хором, радиусными капеллами-нишами и алтарем у света.
- **Купольный дром** с луковичной пирамидой над средокрестием; **двуск. крыша** с золотým конёжным конвалняем.
- **Интерьер**: трёхневая базилика с аркадами колонн, свод-череп, большая мозаика и 8 свечей ритуала, изумрудная ковровая дорожка, парапет-люстры (3 многоstage), скамьи, свет-ключи, крипта с резервным LaunchCore.

## 20.2 Пойман и закрыт краш обычного мира (решает «мир не грузится» и «locate не работает»)
- `OvergrownTempleStructure`: наш сид режущий `ArrayIndexOutOfBoundsException — Index 9 out of bounds for length 9`: перебор сиделки высот давал 16 замеров в массив на 9 → любой проходящий обычный чанк сбирался красно-снег. Шаг петли поднят до 12 (3×3 = 9 замеров) — теперь обычный мир с модом грузится спокойно и заброшенный храм генерируется/ищется через /locate.

Не обработан огромный стилобат-подиум, материал идем кладка каменная+слабчайшие выступы текстурной базой.
