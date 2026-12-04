#!/usr/bin/env bash
# v0.49.0 — живая проверка городского закона Элисара на настоящем сервере Forge.
#
# Проверяем в игре то, что просил игрок:
#   1) страж патрулирует по дороге (а не стоит и не бродит наугад);
#   2) удар по стражу даёт ответный удар и предупреждение, но НЕ убивает;
#   3) убийство при свидетелях даёт розыск, а после смерти игрок НЕ сажается
#      в тюрьму и НЕ теряет вещи (v0.57.0: тюрьма и конфискация удалены).
#
# Скрипт работает на одноразовом сервере из CI.
#
# ВАЖНО: город Элисара стоит вокруг нуля (дороги в радиусе ~230 блоков),
# а не в сотнях. Пробы ищут настоящую площадь из плана города.
set -uo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
# Отчёт пишем в ci-out: его потом публикует publish_frames.sh, и по тексту
# видно, какая именно проверка не прошла (логи джобы извне недоступны).
mkdir -p ci-out
LOG="${LOG:-ci-out/elisar-law-probe.txt}"
: > "$LOG"
# Отчёт пишем ещё и прямо в ветку: механизм публикации может не доставить
# файл из ci-out, а без текста пробы падение невозможно расследовать.
DIRECT="reports/ci_diag/elisar-law__probe.txt"
mkdir -p reports/ci_diag
: > "$DIRECT"
DIAG_SAVE="$LOG"
LOG="$LOG"

# Площадь и дорога центрального города Элисара (см. data/riftworld/city/plan.json).
# Высота НЕ выдумывается: её спрашивает у сервера проба v49_city_ground,
# потому что рельеф города меняется, а страж, поставленный в воздухе, падает
# и не появляется — проба честно падала «не удалось заспавнить стражей».
CITY_X=-28
CITY_Z=50
CITY_Y=118

# RCON на живом сервере периодически рвёт соединение («connection closed»):
# запрос не доходит, а проба падает на нём, хотя мод здесь ни при чём.
# Повторяем оборванный запрос — обрыв связи не повод ронять проверку.
rq() {
  local attempt=1 out
  while [ "$attempt" -le 3 ]; do
    out=$(python3 tools/rcon.py --password "${RCON_PW:-riftci}" --log '' --timeout 90 "$@" 2>&1) && {
      printf '%s\n' "$out"
      return 0
    }
    case "$out" in
      *"connection closed"*|*"Broken pipe"*|*"Connection reset"*|*"Connection refused"*|*"Errno 111"*|*"unreachable"*)
        # Errno 111 (Connection refused) — это тоже оборванная связь: клиент
        # или RCON не успел переподключиться после перезапуска сервера.
        # Раньше этот случай не попадал в список и ронял проверку целиком.
        log "   RCON оборвался (попытка $attempt/3), повторяем"
        sleep 3
        attempt=$((attempt + 1))
        ;;
      *)
        printf '%s\n' "$out"
        return 1
        ;;
    esac
  done
  printf '%s\n' "$out"
  return 1
}

# Пробе нужен ИГРОК в мире: ударить стража и умереть нельзя
# без настоящего игрока. В джобе sea-check клиент уже поднят визуальным
# прогоном, а в отдельной рабочей петле его надо поднять здесь.
ensure_player() {
  local players
  players=$(rq list 2>&1 || true)
  if [[ "$players" == *TestPlayer* ]]; then
    log '   игрок TestPlayer уже в игре'
    return 0
  fi
  log '   игрока в игре нет — поднимаем клиент'
  sudo apt-get update -qq
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq xvfb openbox x11-utils xdotool \
    libgl1 libglx-mesa0 libxi6 libxxf86vm1 libxfixes3 libxrender1 libxkbcommon0 libsm6 libopenal1 >/dev/null
  mkdir -p ci/law-run/client/config
  cat > ci/law-run/client/options.txt <<'OPTS'
tutorialStep:none
onboardAccessibility:false
skipMultiplayerWarning:true
joinedFirstServer:true
renderDistance:12
simulationDistance:8
maxFps:30
guiScale:2
graphicsMode:1
renderClouds:false
pauseOnLostFocus:false
narrator:0
soundCategory_master:0.0
fullscreen:true
gamma:1.0
hideGui:true
bobView:false
overrideWidth:800
overrideHeight:600
mipmapLevels:0
entityDistanceScaling:1.0
OPTS
  # Сервер должен быть готов принимать игрока: клиент, подключившийся
  # раньше, чем сервер закончил старт, сразу отваливается.
  for _ in $(seq 1 40); do
    rq list >/dev/null 2>&1 && break
    sleep 2
  done
  export DISPLAY=:99 LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=llvmpipe MESA_GL_VERSION_OVERRIDE=3.3
  export DISPLAY
  Xvfb :99 -screen 0 800x600x24 -nolisten tcp >ci-out/law-xvfb.log 2>&1 &
  openbox >ci-out/law-openbox.log 2>&1 &
  for _ in $(seq 1 30); do xdpyinfo -display :99 >/dev/null 2>&1 && break; sleep 1; done
  ( cd mod
    chmod +x gradlew
    ./gradlew runClient --no-daemon --console=plain -PrunDir="$PWD/../ci/law-run" -PautoJoin=127.0.0.1:25565
  ) >ci-out/law-client.log 2>&1 &
  for _ in $(seq 1 200); do
    players=$(rq list 2>&1 || true)
    [[ "$players" == *TestPlayer* ]] && break
    sleep 3
  done
  [[ "${players:-}" == *TestPlayer* ]] || fail "Клиент не подключился: без игрока проба закона бессмысленна"
  log '   клиент подключился'
}
fail() {
  echo "::error title=Elisar law probe::$*"
  # Причина падения — в текстовый отчёт, иначе её не увидеть снаружи.
  { echo "FAIL: $*"; echo "--- конец отчёта пробы ---"; } >> "$DIRECT" 2>/dev/null || true
  { echo "FAIL: $*"; echo "--- конец отчёта пробы ---"; } >> "$LOG" 2>/dev/null || true
  # Весь отчёт пробы — ОДНОЙ аннотацией CI: API отдаёт limited список, и
  # по одной строке на аннотацию половина отчёта терялась.
  if [ -s "$DIRECT" ]; then
    NOTICE=$(head -c 1800 "$DIRECT" | tr '\r\n' ' ' || true)
    echo "::error title=Отчёт пробы закона::$(printf '%s' "$NOTICE" | tr '%' '%25' || true)"
  fi
  exit 1
}
log() {
  echo "$*" | tee -a "$LOG"
  echo "$*" >> "$DIRECT" 2>/dev/null || true
}

log '== v0.49.0: проверка городского закона Элисара на живом сервере =='
ensure_player
rq gamerule doMobLoot true >/dev/null

# ВАЖНО: без загруженных чанков getHeight отдаёт высоту генератора (дно
# океана, Y≈62), и страж, поставленный на такую точку, просто не появляется.
# Поэтому сначала держим центр города загруженным.
rq execute in riftworld:elisar run forceload add -96 16 -96 96 >/dev/null 2>&1 || true
rq execute in riftworld:elisar run forceload add -64 16 16 96 >/dev/null 2>&1 || true
sleep 6

# Спрашиваем у сервера настоящую точку дороги и высоту земли.
GROUND_INFO=$(rq execute in riftworld:elisar run riftstruct v49_city_ground 2>&1 | tr '\r\n' '  ' || true)
log "   v49_city_ground -> ${GROUND_INFO:0:300}"
if [[ "$GROUND_INFO" == *"spot="* ]]; then
  # spot= — центр площади с настоящей высотой земли: там гарантированно
  # твёрдый грунт, а не дно океана.
  SPOT=$(echo "$GROUND_INFO" | sed -n 's/.*spot=\([^ ]*\).*/\1/p')
  CITY_X=$(echo "$SPOT" | cut -d, -f1)
  CITY_Y=$(echo "$SPOT" | cut -d, -f2)
  CITY_Z=$(echo "$SPOT" | cut -d, -f3)
  log "   площадь города: $CITY_X,$CITY_Y,$CITY_Z (дорога: $(echo "$GROUND_INFO" | sed -n 's/.*road=\([^ ]*\).*/\1/p'))"
elif [[ "$GROUND_INFO" == *"road="* ]]; then
  ROAD=$(echo "$GROUND_INFO" | sed -n 's/.*road=\([^ ]*\).*/\1/p')
  CITY_X=$(echo "$ROAD" | cut -d, -f1)
  CITY_Y=$(echo "$ROAD" | cut -d, -f2)
  CITY_Z=$(echo "$ROAD" | cut -d, -f3)
  log "   дорога города: $CITY_X,$CITY_Y,$CITY_Z"
else
  # Пробы может ещё не быть в сборке — тогда берём заведомо верную точку
  # центральной площади из плана города (см. data/riftworld/city/plan.json).
  log "   проба v49_city_ground недоступна, беру запасную точку площади"
  CITY_X=-28
  CITY_Y=118
  CITY_Z=50
fi

# ---------------------------------------------------------------- 1. патруль
log '-- 1) страж идёт по дороге, а не стоит на месте'
rq execute in riftworld:elisar run tp TestPlayer "$CITY_X" "$CITY_Y" "$CITY_Z" 0 0 >/dev/null 2>&1 || true
sleep 8
# RCON исполняет команды в обычном мире, а стражей мы ставим в Элисаре:
# команду надо вести через 'execute in riftworld:elisar', иначе она бьёт
# несуществующую цель и цепочка закона рвётся.
rq execute in riftworld:elisar run kill '@e[type=riftworld:elisar_guard]' >/dev/null 2>&1 || true
# v0.58.1: ворота живости — дальше счётчик «найдено стражей: 0» не отличает
# пустую площадь от мёртвого RCON и жжёт минуты на перебор высот вслепую.
LIVE=$(rq forge tps 2>&1 || true)
[[ "$LIVE" == *'Mean TPS'* ]] || fail "Сервер недоступен по RCON перед призывом стражей: ${LIVE:0:200}"
# Ставим стражей прямо на городскую площадь: витрина v40_gear стоит на 760,760
# (вне города) и для проверки патруля не годится.
# Пробуем несколько высот: если земля ниже, страж провалится и не появится.
SPAWNED=0
for dy in 0 1 2 3 4 -1 -2; do
  SY=$((CITY_Y + dy))
  for i in 1 2 3; do
    # Ответ сервера на summon — в отчёт: по нему видно, что именно не так
    # («Неизвестный тип сущности», «Не удалось создать» и т.п.).
    SUM=$(rq execute in riftworld:elisar run summon riftworld:elisar_guard \
      "$CITY_X" "$SY" "$CITY_Z" '{PersistenceRequired:1b}' 2>&1 | tr '\r\n' ' ' || true)
    log "   summon на высоте $SY -> ${SUM:0:170}"
    sleep 0.4
  done
  sleep 2
  # Считаем стражей через 'execute as @e[...] run data get entity @s Pos':
  # селектор берёт ВСЕХ стражей измерения, а не только тех, кто попал в
  # радиус позиции команды (ради 'if entity' без distance — три блока).
  COUNT=$(rq execute in riftworld:elisar as @e[type=riftworld:elisar_guard] \
    run data get entity @s Pos 2>&1 | grep -c 'entity data' || true)
  GUARDS="guards=$COUNT"
  log "   найдено стражей: $COUNT"
  if [ "${COUNT:-0}" -ge 1 ]; then
    SPAWNED=1
    CITY_Y=$SY
    break
  fi
done
if [ "$SPAWNED" != 1 ]; then
  fail "Не удалось заспавнить стражей ни на одной высоте около $CITY_X,$CITY_Y,$CITY_Z"
fi
log "   стражей рядом: 1+ (высота $CITY_Y)"

# Позиция стража до и через 15 секунд: он обязан ДВИГАТЬСЯ по маршруту.
POS1=$(rq execute in riftworld:elisar run data get entity '@e[type=riftworld:elisar_guard,limit=1]' Pos 2>&1 | tr -d '\n' || true)
PATROL1=$(rq execute in riftworld:elisar run riftstruct v49_guard_patrol 2>&1 | tr '\r\n' '  ' || true)
log "   состояние стража: ${PATROL1:0:300}"
sleep 15
POS2=$(rq execute in riftworld:elisar run data get entity '@e[type=riftworld:elisar_guard,limit=1]' Pos 2>&1 | tr -d '\n' || true)
PATROL2=$(rq execute in riftworld:elisar run riftstruct v49_guard_patrol 2>&1 | tr '\r\n' '  ' || true)
log "   состояние стража: ${PATROL2:0:300}"
log "   позиция стража: $POS1 -> $POS2"
if [[ -z "$POS1" || "$POS1" == *"error"* || "$POS1" == *"Invalid"* ]]; then
  fail "Не удалось прочитать позицию стража: $POS1"
fi
if [[ "$POS1" == "$POS2" ]]; then
  fail "Страж не двигается — патруль по дорогам не работает"
fi
log '   OK: страж идёт по патрулю'

# ---------------------------------------------------------------- 2. ответный удар
log '-- 2) удар по стражу: предупреждение, но НЕ смерть'
rq gamemode survival TestPlayer >/dev/null || true
rq effect give TestPlayer minecraft:resistance 999 4 true >/dev/null || true
sleep 1
HP_BEFORE=$(rq execute in riftworld:elisar run data get entity '@e[type=riftworld:elisar_guard,limit=1]' Health 2>&1 | tr -d '\n' || true)
rq execute in riftworld:elisar run damage '@e[type=riftworld:elisar_guard,limit=1]' 4 minecraft:player_attack by TestPlayer >/dev/null 2>&1 || true
sleep 2
HP_AFTER=$(rq execute in riftworld:elisar run data get entity '@e[type=riftworld:elisar_guard,limit=1]' Health 2>&1 | tr -d '\n' || true)
log "   здоровье стража: $HP_BEFORE -> $HP_AFTER"
# Здоровье сравниваем ЧИСЛОМ: подстрока '0.0' встречается и в живом
# здоровье '40.0f', и проверка на смерть срабатывала ложно.
HP_NUM=$(echo "$HP_AFTER" | sed -n 's/.*\[\([0-9.]*\)f\].*/\1/p')
if [[ -n "$HP_NUM" ]] && awk "BEGIN{exit !($HP_NUM <= 0)}"; then
  fail "Страж погиб от удара игрока — он должен только предупреждать (hp=$HP_NUM)"
fi
if [[ -z "$HP_AFTER" || "$HP_AFTER" == *"error"* || "$HP_AFTER" == *"Invalid"* ]]; then
  fail "Не удалось прочитать здоровье стража: $HP_AFTER"
fi
log '   OK: страж выжил и предупредил'

# Игрок должен остаться жив: если он погиб раньше (падение, ответный удар
# стража), команда смерти ниже не сработает и цепочка закона развалится
# молча.
PLAYER_HP=$(rq execute in riftworld:elisar as TestPlayer run data get entity @s Health 2>&1 | tr -d '\n' || true)
log "   здоровье игрока после удара: $PLAYER_HP"
if [[ "$PLAYER_HP" != *"entity data"* ]]; then
  fail "Игрок погиб до проверки тюрьмы: $PLAYER_HP"
fi

# ---------------------------------------------------------------- 3. тюрьмы нет
# v0.57.0: тюрьма, камера, склад и конфискация удалены из мода. Проба v49_elisar_law
# больше не существует — вместо неё проверяем, что закон не сажает игрока в клетку
# и не забирает его вещи.
log '-- 3) тюрьмы больше нет: закон не сажает и не конфискует'

# ---------------------------------------------------------------- 4. вся цепочка
# Убил стража, город видел -> розыск -> смерть -> обычное возрождение без тюрьмы.
log '-- 4) полная цепочка: убийство при свидетелях -> розыск -> смерть -> без тюрьмы'
rq gamemode survival TestPlayer >/dev/null || true
# v0.57.0: кладём игроку маркерные вещи — после смерти они должны либо
# остаться при нём, либо лежать дропом на земле (ванильное поведение).
# Исчезновение маркера означало бы конфискацию, которой больше нет.
rq give TestPlayer riftworld:aurite_ingot 5 >/dev/null 2>&1 || true
rq give TestPlayer riftworld:elisar_ducat 3 >/dev/null 2>&1 || true
sleep 1

# Ставим НЕСКОЛЬКО стражей рядом: один убит, остальные видят убийство.
for i in 1 2 3; do
  rq execute in riftworld:elisar run summon riftworld:elisar_guard \
    "$CITY_X" "$CITY_Y" "$CITY_Z" '{PersistenceRequired:1b}' >/dev/null 2>&1 || true
  sleep 0.5
done
# v0.58.0: свои свидетели-жители. Обычные горожане теперь живут по распорядку
# (уходят работать, спать, молиться), и полагаться на случайных прохожих
# нельзя. Свежепоставленные жители первые 60 секунд никуда не уходят
# (ворота WorkGoal по tickCount), срок проверки — около 10 секунд.
for i in 1 2 3; do
  rq execute in riftworld:elisar run summon riftworld:elisar_villager \
    "$CITY_X" "$CITY_Y" "$CITY_Z" '{PersistenceRequired:1b}' >/dev/null 2>&1 || true
  sleep 0.5
done
sleep 3
# Убиваем ОДНОГО стража от руки игрока: остальные — свидетели.
rq execute in riftworld:elisar run summon riftworld:elisar_guard \
  "$CITY_X" "$CITY_Y" "$CITY_Z" '{PersistenceRequired:1b}' >/dev/null 2>&1 || true
sleep 2
rq execute in riftworld:elisar run damage '@e[type=riftworld:elisar_guard,limit=1,sort=nearest]' 1000 minecraft:player_attack by TestPlayer >/dev/null 2>&1 || true
sleep 3

LAW=$(rq execute in riftworld:elisar positioned "$CITY_X" "$CITY_Y" "$CITY_Z" run riftstruct v49_law_state 2>&1 | tr '\r\n' '  ' || true)
log "   riftstruct v49_law_state -> ${LAW:0:400}"
if [[ "$LAW" == *"wanted=1"* ]]; then
  log '   OK: игрок в розыске (город видел убийство)'
else
  fail "Игрок не попал в розыск после убийства стража при свидетелях: $LAW"
fi

# v0.57.0: убиваем самого игрока — он должен просто возродиться живым,
# без камеры и без потери вещей. Игрок тоже в измерении Элисара.
# Перед смертью убеждаемся, что игрок ЖИВ и стоит в городе: если он уже
# погиб от падения или от руки стража, команда kill не сделает ничего, и
# цепочка закона молча развалится.
PLIVE=$(rq execute in riftworld:elisar as TestPlayer run data get entity @s Health 2>&1 | tr -d '\n' || true)
PPOS=$(rq execute in riftworld:elisar as TestPlayer run data get entity @s Pos 2>&1 | tr -d '\n' || true)
log "   игрок перед смертью: hp=$PLIVE pos=$PPOS"
if [[ "$PLIVE" == *"entity data"* ]]; then
  # v0.57.0: сначала кладём маркерные вещи и ПРОВЕРЯЕМ выдачу. Если give
  # не дошёл (RCON, рассинхрон), то пустой инвентарь после смерти ничего
  # не доказывает — проба должна честно сказать «не смогла выдать», а не
  # кричать про конфискацию.
  rq execute in riftworld:elisar as TestPlayer run give @s riftworld:aurite_ingot 5 >/dev/null 2>&1 || true
  rq execute in riftworld:elisar as TestPlayer run give @s riftworld:elisar_ducat 3 >/dev/null 2>&1 || true
  sleep 1
  PINV=$(rq execute in riftworld:elisar as TestPlayer run data get entity @s Inventory 2>&1 | tr -d '\n' || true)
  log "   инвентарь перед смертью: ${PINV:0:160}"
  if [[ "$PINV" != *'riftworld:aurite_ingot'* ]]; then
    fail "Проба не смогла выдать маркерные вещи перед смертью — проверять нечего: ${PINV:0:160}"
  fi
  # Убиваем через kill: команда damage с player_attack от самого игрока
  # отвергается сервером (самоубийство), игрок остаётся живым, и событие
  # смерти не наступает. kill работает так же, как для стражей выше.
  rq execute in riftworld:elisar run kill '@e[type=minecraft:player,name=TestPlayer]' >/dev/null 2>&1 || true
else
  fail "Игрок уже мёртв перед проверкой тюрьмы: $PLIVE"
fi
# Возрождение игрока занимает время: ждём, пока он снова появится в мире.
#
# ВАЖНО: клиент в CI не нажимает «Возродиться» сам — он остаётся на экране
# смерти, и событие возрождения не наступает. Поэтому проба сама жмёт кнопку
# (она в центре экрана), а если не помогло — воскрешает игрока сервером
# (v49_revive сбрасывает счётчик смерти и возвращает здоровье).
for _ in $(seq 1 12); do
  ALIVE=$(rq execute in riftworld:elisar as TestPlayer run data get entity @s Pos 2>&1 | tr -d '\n' || true)
  [[ "$ALIVE" == *"entity data"* ]] && break
  # Кнопка «Возродиться» в центре экрана. Окно сначала поднимаем и
  # активируем: клик в неактивное окно Minecraft не доходит.
  WID=$(xdotool search --onlyvisible --name Minecraft 2>/dev/null | head -1 || true)
  if [ -n "$WID" ]; then
    xdotool windowraise "$WID" >/dev/null 2>&1 || true
    xdotool windowactivate "$WID" >/dev/null 2>&1 || true
    sleep 0.4
    for _ in $(seq 1 4); do
      xdotool mousemove --window "$WID" 400 330 click 1 >/dev/null 2>&1 || true
      sleep 0.3
      xdotool mousemove --window "$WID" 400 260 click 1 >/dev/null 2>&1 || true
      sleep 0.3
    done
  else
    log '   окно Minecraft не найдено — некому нажать «Возродиться»'
  fi
  sleep 1
done
# Серверное воскрешение: клиент в CI безгласый, кнопку нажать некому.
REVIVE=$(rq execute in riftworld:elisar run riftstruct v49_revive 2>&1 | tr '\r\n' '  ' || true)
log "   воскрешение -> ${REVIVE:0:200}"
sleep 2
# Теперь игрок снова в мире: v0.57.0 закон НЕ сажает его в камеру, поэтому
# ждём только самого возрождения.
for _ in $(seq 1 10); do
  ALIVE=$(rq execute in riftworld:elisar as TestPlayer run data get entity @s Pos 2>&1 | tr -d '\n' || true)
  [[ "$ALIVE" == *"entity data"* ]] && break
  sleep 1
done
sleep 4
# Состояние игрока: важно понимать, ЖИВ он после нажатия «Возродиться» или
# всё ещё висит на экране смерти.
PSTATE=$(rq execute in riftworld:elisar as TestPlayer run data get entity @s Health 2>&1 | tr -d '\n' || true)
PPOS2=$(rq execute in riftworld:elisar as TestPlayer run data get entity @s Pos 2>&1 | tr -d '\n' || true)
log "   игрок после смерти: hp=$PSTATE pos=$PPOS2"
LAW2=$(rq execute in riftworld:elisar positioned "$CITY_X" "$CITY_Y" "$CITY_Z" run riftstruct v49_law_state 2>&1 | tr '\r\n' '  ' || true)
log "   после смерти -> ${LAW2:0:400}"

# v0.57.0: после смерти в розыске игрок НЕ сажается в тюрьму.
if [[ "$LAW2" == *"jailed=1"* ]]; then
  fail "Игрок посажен в тюрьму, хотя тюрьма удалена в v0.57.0: $LAW2"
fi
if [[ "$LAW2" == *"jailed=0"* ]]; then
  log '   OK: игрок НЕ посажен в тюрьму (тюрьма удалена)'
else
  fail "Проба закона не сообщила про тюрьму (ожидалось jailed=0): $LAW2"
fi

# v0.57.0: вещи НЕ конфискуются — маркер должен пережить смерть.
# Ванильное поведение: при смерти вещи ПАДАЮТ НА ЗЕМЛЮ рядом с местом гибели,
# а инвентарь после возрождения пуст. Это норма, а не конфискация, поэтому
# проверять «непустой инвентарь» нельзя — так проба и падала в CI.
# Конфискация — это когда вещи ИСЧЕЗЛИ: их нет ни в инвентаре, ни на земле.
# Маркер (слиток аурита) либо при игроке (не умирал / keepInventory /
# подобрал обратно), либо лежит дропом у места гибели.
PINV2=$(rq execute in riftworld:elisar as TestPlayer run data get entity @s Inventory 2>&1 | tr -d '\n' || true)
log "   инвентарь после смерти: ${PINV2:0:200}"
MARKER_OK=0
MARKER_WHERE=''
if [[ "$PINV2" == *'riftworld:aurite_ingot'* ]]; then
  MARKER_OK=1
  MARKER_WHERE='в инвентаре игрока'
else
  # Место гибели — позиция игрока перед смертью (формат NBT: [-25.7d, 104.2d, 60.5d]).
  DEATH_POS=$(printf '%s' "$PPOS" | sed 's/.*\[//; s/\].*//; s/d//g')
  DX=$(printf '%s' "$DEATH_POS" | cut -d, -f1 | tr -d ' ')
  DY=$(printf '%s' "$DEATH_POS" | cut -d, -f2 | tr -d ' ')
  DZ=$(printf '%s' "$DEATH_POS" | cut -d, -f3 | tr -d ' ')
  if [ -n "$DX" ] && [ -n "$DY" ] && [ -n "$DZ" ]; then
    DROP=$(rq execute in riftworld:elisar positioned "$DX" "$DY" "$DZ" run data get entity '@e[type=minecraft:item,distance=..30,nbt={Item:{id:"riftworld:aurite_ingot"}},limit=1]' Item 2>&1 | tr -d '\n' || true)
    log "   дроп у места гибели ($DX $DY $DZ): ${DROP:0:160}"
    if [[ "$DROP" == *'has the following entity data'* ]]; then
      MARKER_OK=1
      MARKER_WHERE='дропом на земле (ванильное поведение)'
    fi
  else
    log "   не разобрать координаты гибели из: ${PPOS:0:120}"
  fi
fi
if [ "$MARKER_OK" -eq 1 ]; then
  log "   OK: маркерные вещи пережили смерть ($MARKER_WHERE, конфискации нет)"
else
  fail "Маркерные вещи исчезли после смерти — их нет ни в инвентаре, ни дропом у места гибели: inv=${PINV2:0:120}"
fi

# Розыск после смерти сохраняется: он живёт в данных мира и не обнуляется.
if [[ "$LAW2" == *"wanted=1"* ]]; then
  log '   OK: розыск сохранился после смерти'
else
  fail "Розыск пропал после смерти — он должен жить в данных мира: $LAW2"
fi

log 'OK: городской закон Элисара проверен на живом сервере.'
echo '--- конец отчёта пробы ---' >> "$DIRECT" 2>/dev/null || true
# Отчёт — в аннотации CI: их читает API, в отличие от логов джобы.
if [ -s "$DIRECT" ]; then
  # head -c обрывает конвейер, и tr ловит SIGPIPE: с pipefail это даёт код 141,
  # и шаг CI падал с «failure», хотя все проверки закона прошли. Поэтому
  # отчёт режем без конвейера, а в конце скрипта стоит явный exit 0.
  NOTICE=$(head -c 1800 "$DIRECT" | tr '\r\n' ' ' || true)
  echo "::notice title=Отчёт пробы закона::$(printf '%s' "$NOTICE" | tr '%' '%25' || true)"
fi

# Все проверки выше прошли — выходим с успехом явно.
exit 0
