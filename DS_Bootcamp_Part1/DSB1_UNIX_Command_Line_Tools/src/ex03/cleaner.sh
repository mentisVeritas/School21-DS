#!/bin/sh
# Указываем системе: запускать этот файл через оболочку sh (shell).

# Входной файл: по умолчанию ../ex02/hh_sorted.csv (отсортированная таблица).
input="${1:-../ex02/hh_sorted.csv}"

# awk — программа для построчной обработки текста. Код в кавычках выполняется для каждой строки.
awk '
# BEGIN — выполнить один раз перед чтением файла. FS = "\"" — разделитель полей кавычка (так парсим CSV).
BEGIN { FS = "\"" }

# NR == 1 — если это первая строка (заголовок). Печатаем её как есть и переходим к следующей строке (next).
NR == 1 {
  print $0
  next
}
# Дальше обрабатываем только строки с данными. $0 = вся строка, $2 = id, $4 = created_at, $6 = name, $8 = has_test, $10 = alternate_url.
{
  name = $6
  n = 0
  # index(строка, подстрока) — позиция подстроки. Ищем "Junior", "Middle", "Senior"; если нашли — запоминаем позицию и слово в массивы pos и word.
  pj = index(name, "Junior"); if (pj > 0) { n++; pos[n] = pj; word[n] = "Junior" }
  pm = index(name, "Middle"); if (pm > 0) { n++; pos[n] = pm; word[n] = "Middle" }
  ps = index(name, "Senior"); if (ps > 0) { n++; pos[n] = ps; word[n] = "Senior" }
  # Сортируем найденные слова по позиции в строке (пузырёк): чтобы порядок был как в названии (например Middle/Senior).
  for (i = 1; i <= n; i++)
    for (j = i + 1; j <= n; j++)
      if (pos[j] < pos[i]) {
        t = pos[i]; pos[i] = pos[j]; pos[j] = t
        w = word[i]; word[i] = word[j]; word[j] = w
      }
  result = "-"
  if (n > 0) {
    result = word[1]
    for (i = 2; i <= n; i++) result = result "/" word[i]
  }
  # Собираем строку CSV заново: id, created_at, новый name (Junior/Middle/Senior или "-"), has_test, alternate_url.
  printf "\"%s\",\"%s\",\"%s\",\"%s\",\"%s\"\n", $2, $4, result, $8, $10
}
' "$input" > hh_positions.csv

# Итог: в hh_positions.csv те же строки, но в колонке name только уровень (Junior/Middle/Senior) или "-".