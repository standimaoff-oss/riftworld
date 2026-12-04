#!/usr/bin/env bash
# Real Forge world, new deterministic ocean; never run against a player's world.
set -euo pipefail
mkdir -p ci-out
rq() { python3 tools/rcon.py --password "${RCON_PW:-riftci}" --log '' --timeout 240 "$@"; }
report=ci-out/deep-ocean.txt
selector='@e[type=riftworld:el_gran_maja,tag=deep_test,limit=1]'
# v0.58.1: титан 322 блока длиной и 131 шириной, крейсерская 0.6 блока/тик.
# Без присмотра он за секунды упирается головой в незагруженные чанки
# (для коллизии это стена) и встаёт; data merge следом сбрасывает READY
# через load() и замораживает рысканье — проверки глубины падают вслепую.
# Поэтому зверь ПРИБИТ к центру телепортами: tp не дёргает load()/READY,
# "~" держит ТЕКУЩУЮ высоту (exec as/at!), рысканье 0 держит широкую тушу
# вдоль Z внутри форсированных чанков. Вертикаль и фазы идут своим ходом.
# Кавычки вокруг "~" обязательны: голую тильду bash раскроет в $HOME.
pin_maja() {
  rq execute in riftworld:elisar as "$selector" at @s run tp @s 1715 "~" 2126 0 0 >/dev/null
}
hold_center() {
  local end=$((SECONDS + $1))
  while [ "$SECONDS" -lt "$end" ]; do
    sleep 2
    pin_maja || true
  done
}
rq execute in riftworld:elisar run forceload add 1600 1900 1830 2126 | tee "$report"
rq execute in riftworld:elisar run forceload add 1600 2127 1830 2350 | tee -a "$report"
# Wait for actual full chunks, not just the forceload ticket.
# Сервер только что поднялся, и иногда генератор не успевает за отведённое
# время: колонка остаётся пустой, и проба падала вслепую. Поэтому ждём дольше
# и повторяем форсированную загрузку — ticket мог не дойти до генератора.
for _ in $(seq 1 180); do
  result=$(rq execute in riftworld:elisar if block 1715 -64 2126 minecraft:bedrock run time query gametime 2>&1 || true)
  [[ "$result" == *'The time is'* ]] && break
  rq execute in riftworld:elisar run forceload add 1600 1900 1830 2126 >/dev/null 2>&1 || true
  rq execute in riftworld:elisar run forceload add 1600 2127 1830 2350 >/dev/null 2>&1 || true
  sleep 2
done
[[ "$result" == *'The time is'* ]] || { echo '::error::Deep ocean chunk did not load'; exit 1; }
for point in '1715 2126' '1680 2090' '1750 2160'; do
  read -r x z <<< "$point"
  for start in -57 -27 3 33; do
    cmd=(execute in riftworld:elisar)
    for y in $(seq "$start" $((start+29))); do cmd+=(if block "$x" "$y" "$z" riftworld:elisar_water); done
    cmd+=(run time query gametime)
    result=$(rq "${cmd[@]}")
    [[ "$result" == *'The time is'* ]] || { echo "::error::Missing water at $point y=$start..$((start+29)): $result"; exit 1; }
  done
  result=$(rq execute in riftworld:elisar unless block "$x" -58 "$z" minecraft:air unless block "$x" -58 "$z" riftworld:elisar_water run time query gametime)
  [[ "$result" == *'The time is'* ]] || { echo "::error::Missing seabed at $point y=-58"; exit 1; }
  echo "$point: 120 water blocks y=-57..62, seabed y=-58" | tee -a "$report"
done
rq execute in riftworld:elisar run summon riftworld:el_gran_maja 1715 30 2126 '{Tags:["deep_scout"],Rotation:[0f,0f],NoAI:1b,majaMotionTick:600}' | tee -a "$report"
# READY=1 означает, что ВЕСЬ конверт титана в загруженных чанках и чистой
# воде: это и есть ожидание генерации океана. NoAI-разведчик никуда не
# уплывает — проверка READY в тике идёт раньше ветки NoAI.
scout='@e[type=riftworld:el_gran_maja,tag=deep_scout,limit=1]'
ready_result=''
for _ in $(seq 1 150); do
  ready_result=$(rq execute in riftworld:elisar run data get entity "$scout" majaReady 2>&1 || true)
  [[ "$ready_result" == *'1b'* ]] && break
  sleep 2
done
[[ "$ready_result" == *'1b'* ]] || { echo '::error::Maja never became collision-ready (deep ocean did not generate?)'; exit 1; }
rq execute in riftworld:elisar run kill "$scout" | tee -a "$report"
# Свежий зверь для фазовых проверок: точный тик 600 и точная позиция.
rq execute in riftworld:elisar run summon riftworld:el_gran_maja 1715 30 2126 '{Tags:["deep_test"],Rotation:[0f,0f],majaMotionTick:600}' | tee -a "$report"
sleep 3
rq execute in riftworld:elisar run data get entity "$selector" | tee -a "$report" | grep -q 'majaReady: 1b' || { echo '::error::Submerged Maja is not collision-ready'; exit 1; }
hold_center 19
get_y() {
  rq execute in riftworld:elisar run data get entity "$selector" Pos | tee -a "$report" | python3 -c "
import re,sys
m = re.search(r'\[\s*([-.\deE+]+)d?\s*,\s*([-.\deE+]+)d?\s*,\s*([-.\deE+]+)d?\s*\]', sys.stdin.read())
if not m: raise SystemExit('Cannot parse Pos')
print(float(m.group(2)))
"
}
Y1=$(get_y) || { echo '::error::Cannot read Maja position (rise check)'; exit 1; }
echo "cruise depth after rise: y=$Y1" | tee -a "$report"
# Forge custom-fluid breathing is separate from vanilla water. Wait beyond
# the 300-tick air supply and check both air and health, not just readiness.
rq execute in riftworld:elisar run data get entity "$selector" Air | tee -a "$report" | grep -q '300s' || { echo '::error::Maja is consuming air in Elisar water'; exit 1; }
rq execute in riftworld:elisar run data get entity "$selector" Health | tee -a "$report" | grep -q '1024.0f' || { echo '::error::Submerged Maja lost health'; exit 1; }
# v0.58.0: крейсерская глубина ГУЛЯЕТ — зверь плывёт то выше, то ниже.
# К тику ~1040 цель уже ~35, а не 30: проверяем и глубину, и сам подъём.
rq execute in riftworld:elisar if entity '@e[type=riftworld:el_gran_maja,tag=deep_test,y=28,dy=10,x=1600,dx=230,z=1900,dz=400]' run time query gametime | grep -q 'The time is' || { echo '::error::Maja left the submerged cruising depth'; exit 1; }
python3 - "$Y1" <<'PY' || { echo '::error::Maja did not swim higher (depth wander is dead)'; exit 1; }
import sys
y1 = float(sys.argv[1])
print('rise check: y1 =', y1)
if y1 < 32.0: raise SystemExit('no rise from y=30')
PY
# Опускаемся: прыгаем в фазу глубокой воды (тик 1900, цель ~24) и ждём —
# зверь должен уйти вниз. Фаза задана слиянием, а не ожиданием, поэтому
# проверка не зависит от скорости тиков сервера.
pin_maja || true
rq execute in riftworld:elisar run data merge entity "$selector" '{majaMotionTick:1900}' | tee -a "$report"
hold_center 20
Y2=$(get_y) || { echo '::error::Cannot read Maja position (dive check)'; exit 1; }
echo "cruise depth after dive: y=$Y2" | tee -a "$report"
rq execute in riftworld:elisar if entity '@e[type=riftworld:el_gran_maja,tag=deep_test,y=20,dy=12,x=1600,dx=230,z=1900,dz=400]' run time query gametime | grep -q 'The time is' || { echo '::error::Maja did not settle at the deep cruising depth'; exit 1; }
python3 - "$Y1" "$Y2" <<'PY' || { echo '::error::Maja did not swim lower (depth wander is dead)'; exit 1; }
import sys
y1, y2 = float(sys.argv[1]), float(sys.argv[2])
print('dive check: y1 =', y1, 'y2 =', y2)
if y2 > y1 - 1.0: raise SystemExit('no dive')
PY
# v0.58.0: «хвост из воды» — прыгаем в окно хвоста (тик 1500, пик 1600):
# голова идёт к поверхности, фаза хвоста высокая.
pin_maja || true
rq execute in riftworld:elisar run data merge entity "$selector" '{majaMotionTick:1500}' | tee -a "$report"
hold_center 8
TAIL=$(rq execute in riftworld:elisar positioned 1715 40 2126 run riftstruct v58_maja_state 2>&1 | tr '\r\n' '  ' || true)
echo "tail phase: $TAIL" | tee -a "$report"
python3 - "$TAIL" <<'PY' || { echo '::error::Maja tail-breach phase did not engage'; exit 1; }
import re,sys
m = re.search(r'tail=([0-9.]+)', sys.argv[1])
if not m: raise SystemExit('no tail phase in report')
tail = float(m.group(1))
print('tail phase:', tail)
if tail < 0.5: raise SystemExit('tail phase too low')
PY
rq execute in riftworld:elisar if entity '@e[type=riftworld:el_gran_maja,tag=deep_test,y=40,dy=30,x=1600,dx=230,z=1900,dz=400]' run time query gametime | grep -q 'The time is' || { echo '::error::Maja did not rise for the tail breach'; exit 1; }
rq execute in riftworld:elisar run kill "$selector" | tee -a "$report"
# v0.58.1: океан больше не нужен — отпускаем 435 чанков ПЕРЕД тяжёлыми
# клиентской и городской пробами (куча сервера всего 2.2 ГБ).
rq execute in riftworld:elisar run forceload remove 1600 1900 1830 2126 | tee -a "$report" || true
rq execute in riftworld:elisar run forceload remove 1600 2127 1830 2350 | tee -a "$report" || true
echo 'OK: fresh deep-ocean columns, submerged collision-ready motion, depth wander and tail breach.' | tee -a "$report"
