#!/usr/bin/env bash
# Загрузка материалов дисциплины из ЛК MTI.
# Пароль НЕ хранится на диске: передаётся через переменные окружения.
#   LMS_USER='...' LMS_PASS='...' ./fetch_lms.sh
set -euo pipefail

: "${LMS_USER:?нужен LMS_USER}"
: "${LMS_PASS:?нужен LMS_PASS}"

BASE="https://lms.mti.moscow"
DISC="/student/updiscipline/7363725/1809217/1/1"
OUT="$(dirname "$0")/_lms_raw"
JAR="$OUT/cookies.txt"

mkdir -p "$OUT"
rm -f "$JAR"

# 1. Получаем сессионные cookie (в т.ч. ddos-guard)
curl -s -c "$JAR" -o /dev/null "$BASE/"

# 2. Логин
resp=$(curl -s -b "$JAR" -c "$JAR" -X POST "$BASE/user/login" \
  --data-urlencode "popupUsername=$LMS_USER" \
  --data-urlencode "popupPassword=$LMS_PASS" \
  --data "currentUrl=$DISC")
echo "login: $resp"

if printf '%s' "$resp" | grep -qi 'alertMessage":"[^"]'; then
  echo "ОШИБКА: ЛК вернул сообщение об ошибке входа" >&2
  exit 1
fi

# 3. Страница дисциплины
curl -s -b "$JAR" -c "$JAR" -o "$OUT/discipline.html" "$BASE$DISC"
if grep -q '<h1>Авторизация</h1>' "$OUT/discipline.html"; then
  echo "ОШИБКА: вход не выполнен (снова форма авторизации)" >&2
  exit 1
fi
echo "ok: discipline.html ($(wc -c <"$OUT/discipline.html") bytes)"

# 4. Мероприятия: лабы 1-3 и практикумы 1-2 -> страницы задач
grep -o -E '/event/view/[0-9]+' "$OUT/discipline.html" | sort -u > "$OUT/events.txt"
echo "мероприятий найдено: $(wc -l <"$OUT/events.txt")"

while read -r ev; do
  id=${ev##*/}
  loc=$(curl -s -b "$JAR" -c "$JAR" -o /dev/null -w '%{redirect_url}' "$BASE$ev")
  [ -z "$loc" ] && continue
  task=$(printf '%s' "$loc" | sed -E 's#.*/tasks/view/([0-9]+).*#\1#')
  curl -sL -b "$JAR" -c "$JAR" -o "$OUT/task_$id.html" "$loc"
  echo "event $id -> task $task"
done < "$OUT/events.txt"

# 5. Ссылки на приложенные файлы (методички, шаблоны)
grep -ho -E 'href="[^"]*(getfile|download|file)[^"]*"' "$OUT"/task_*.html 2>/dev/null \
  | sed -E 's/^href="//; s/"$//' | sort -u > "$OUT/files.txt" || true
echo "файлов-ссылок: $(wc -l <"$OUT/files.txt" 2>/dev/null || echo 0)"
