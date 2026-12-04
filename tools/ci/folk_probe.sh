#!/usr/bin/env bash
# v0.58.0 — живая проверка горожан Элисара на настоящем сервере Forge.
#
# Проверяем в игре то, что просил игрок:
#   1) стражи проверяют территории ПАРАМИ (ведущий + ведомый рядом);
#   2) днём торговцы СИДЯТ за прилавками рынка и продают;
#   3) ночью жители уходят по домам и СПЯТ;
#   4) утром жители собираются у храма и МОЛЯТСЯ.
#
# Проба идёт шагом джобы law-probe ПОСЛЕ проверки закона: сервер уже поднят,
# клиент подключён. Своего клиента пробе не нужно — время суток ставится
# командой, поведение читается пробами v58.
set -uo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
mkdir -p ci-out
LOG="${LOG:-ci-out/folk-probe.txt}"
: > "$LOG"
DIRECT="reports/ci_diag/elisar-folk__probe.txt"
mkdir -p reports/ci_diag
: > "$DIRECT"

# Главная площадь-рынок (см. data/riftworld/city/plan.json) и храмовый квартал.
PLAZA_X=-29
PLAZA_Z=50
TEMPLE_X=142
TEMPLE_Z=-121

# RCON на живом сервере периодически рвёт соединение: повтор оборванного
# запроса, как в пробе закона.
rq() {
  local attempt=1 out
  while [ "$attempt" -le 3 ]; do
    out=$(python3 tools/rcon.py --password "${RCON_PW:-riftci}" --log '' --timeout 90 "$@" 2>&1) && {
      printf '%s\n' "$out"
      return 0
    }
    case "$out" in
      *"connection closed"*|*"Broken pipe"*|*"Connection reset"*|*"Connection refused"*|*"Errno 111"*|*"unreachable"*)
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

fail() {
  echo "::error title=Elisar folk probe::$*"
  { echo "FAIL: $*"; echo "--- конец отчёта пробы ---"; } >> "$DIRECT" 2>/dev/null || true
  { echo "FAIL: $*"; echo "--- конец отчёта пробы ---"; } >> "$LOG" 2>/dev/null || true
  if [ -s "$DIRECT" ]; then
    NOTICE=$(head -c 1800 "$DIRECT" | tr '\r\n' ' ' || true)
    echo "::error title=Отчёт пробы горожан::$(printf '%s' "$NOTICE" | tr '%' '%25' || true)"
  fi
  exit 1
}

log() {
  echo "$*" | tee -a "$LOG"
  echo "$*" >> "$DIRECT" 2>/dev/null || true
}

# Число из kind=.. отчёта вида "sitting=3".
num() {
  printf '%s' "$2" | sed -n "s/.*$1=\([0-9][0-9]*\).*/\1/p" | head -1
}

log '== v0.58.0: проверка горожан Элисара на живом сервере =='
PLAYERS=$(rq list 2>&1 || true)
if [[ "$PLAYERS" == *TestPlayer* ]]; then
  log '   игрок TestPlayer в игре'
else
  log '   игрока нет — горожан проверяем без него (время ставится командой)'
fi

# Держим город загруженным: рынок и отряды строятся только в живых чанках.
rq execute in riftworld:elisar run forceload add -96 16 -96 96 >/dev/null 2>&1 || true
rq execute in riftworld:elisar run forceload add -64 16 16 96 >/dev/null 2>&1 || true
rq execute in riftworld:elisar run forceload add 100 -180 180 -80 >/dev/null 2>&1 || true
sleep 6

# Настоящая высота площади — у серверной пробы, а не из головы.
GROUND_INFO=$(rq execute in riftworld:elisar run riftstruct v49_city_ground 2>&1 | tr '\r\n' '  ' || true)
log "   v49_city_ground -> ${GROUND_INFO:0:200}"
if [[ "$GROUND_INFO" == *"spot="* ]]; then
  SPOT=$(echo "$GROUND_INFO" | sed -n 's/.*spot=\([^ ]*\).*/\1/p')
  PLAZA_X=$(echo "$SPOT" | cut -d, -f1)
  PLAZA_Y=$(echo "$SPOT" | cut -d, -f2)
  PLAZA_Z=$(echo "$SPOT" | cut -d, -f3)
else
  PLAZA_Y=104
  log "   высота площади неизвестна, беру $PLAZA_Y"
fi
log "   площадь рынка: $PLAZA_X,$PLAZA_Y,$PLAZA_Z"

# Игрок встаёт на площадь: смотритель поселений строит рынок и отряды.
rq execute in riftworld:elisar run tp TestPlayer "$PLAZA_X" "$PLAZA_Y" "$PLAZA_Z" 0 0 >/dev/null 2>&1 || true
rq execute in riftworld:elisar run gamemode creative TestPlayer >/dev/null 2>&1 || true
sleep 12

# ---------------------------------------------------------------- 1. пары
log '-- 1) стражи патрулируют парами'
rq execute in riftworld:elisar run time set 4000 >/dev/null 2>&1 || true
rq execute in riftworld:elisar run kill '@e[type=riftworld:elisar_guard]' >/dev/null 2>&1 || true
sleep 2
# Двоих рядом на площадь — пара должна сойтись и пойти вместе.
rq execute in riftworld:elisar run summon riftworld:elisar_guard "$PLAZA_X" "$PLAZA_Y" "$PLAZA_Z" '{PersistenceRequired:1b}' >/dev/null 2>&1 || true
rq execute in riftworld:elisar run summon riftworld:elisar_guard "$((PLAZA_X + 3))" "$PLAZA_Y" "$PLAZA_Z" '{PersistenceRequired:1b}' >/dev/null 2>&1 || true
sleep 25
# Пару ищем ОТ СТРАЖА, а не от площади: за 25 секунд она могла уйти по маршруту.
PAIR=$(rq execute in riftworld:elisar as '@e[type=riftworld:elisar_guard,limit=1]' at @s run riftstruct v58_guard_pair 2>&1 | tr '\r\n' '  ' || true)
log "   v58_guard_pair -> ${PAIR:0:300}"
if [[ "$PAIR" == *"need_two"* ]]; then
  fail "Пары нет — второй страж не появился: $PAIR"
fi
if [[ "$PAIR" != *"paired=1"* ]]; then
  fail "Стражи не сошлись в пару (ждали 25 c): $PAIR"
fi
log '   OK: стражи идут парой'

# ---------------------------------------------------------------- 2. рынок
log '-- 2) днём торговцы сидят за прилавками'
rq execute in riftworld:elisar run time set 4000 >/dev/null 2>&1 || true
sleep 20
MARKET=$(rq execute in riftworld:elisar positioned "$PLAZA_X" "$PLAZA_Y" "$PLAZA_Z" run riftstruct v58_villager_state 2>&1 | tr '\r\n' '  ' || true)
log "   v58_villager_state -> ${MARKET:0:300}"
if [[ "$MARKET" != *"market=1"* ]]; then
  fail "Проба вызвана не в торговое время: $MARKET"
fi
SIT=$(num sitting "$MARKET")
STALL_N=$(num atStall "$MARKET")
if [ "${SIT:-0}" -lt 3 ]; then
  fail "За прилавками почти никто не сидит (сидят: ${SIT:-0}): $MARKET"
fi
if [ "${STALL_N:-0}" -lt 3 ]; then
  fail "Торговцы разбрелись с прилавков (у стоек: ${STALL_N:-0}): $MARKET"
fi
log "   OK: сидят за прилавками: $SIT, у стоек: $STALL_N"

# ---------------------------------------------------------------- 3. ночь
log '-- 3) ночью жители спят по домам'
rq execute in riftworld:elisar run time set 18000 >/dev/null 2>&1 || true
sleep 35
NIGHT=$(rq execute in riftworld:elisar positioned "$PLAZA_X" "$PLAZA_Y" "$PLAZA_Z" run riftstruct v58_villager_state 2>&1 | tr '\r\n' '  ' || true)
log "   v58_villager_state -> ${NIGHT:0:300}"
if [[ "$NIGHT" != *"night=1"* ]]; then
  fail "Проба вызвана не ночью: $NIGHT"
fi
SLEEP_N=$(num sleeping "$NIGHT")
if [ "${SLEEP_N:-0}" -lt 3 ]; then
  fail "Ночью почти никто не спит (спят: ${SLEEP_N:-0}): $NIGHT"
fi
log "   OK: спят: $SLEEP_N"

# ---------------------------------------------------------------- 4. храм
log '-- 4) утром жители молятся у храма'
rq execute in riftworld:elisar run time set 100 >/dev/null 2>&1 || true
# Игрок — на храмовую площадь: там появится свой отряд горожан.
rq execute in riftworld:elisar run tp TestPlayer 140 120 -113 0 0 >/dev/null 2>&1 || true
sleep 30
TEMPLE=$(rq execute in riftworld:elisar positioned "$TEMPLE_X" 110 "$TEMPLE_Z" run riftstruct v58_villager_state 2>&1 | tr '\r\n' '  ' || true)
log "   v58_villager_state -> ${TEMPLE:0:300}"
if [[ "$TEMPLE" != *"morning=1"* ]]; then
  fail "Проба вызвана не утром: $TEMPLE"
fi
PRAY_N=$(num praying "$TEMPLE")
NEAR_N=$(num nearTemple "$TEMPLE")
if [ "${PRAY_N:-0}" -lt 2 ]; then
  fail "У храма почти никто не молится (молятся: ${PRAY_N:-0}, рядом: ${NEAR_N:-0}): $TEMPLE"
fi
log "   OK: молятся у храма: $PRAY_N (рядом: $NEAR_N)"

log 'OK: горожане Элисара проверены на живом сервере.'
echo '--- конец отчёта пробы ---' >> "$DIRECT" 2>/dev/null || true
if [ -s "$DIRECT" ]; then
  NOTICE=$(head -c 1800 "$DIRECT" | tr '\r\n' ' ' || true)
  echo "::notice title=Отчёт пробы горожан::$(printf '%s' "$NOTICE" | tr '%' '%25' || true)"
fi
exit 0
