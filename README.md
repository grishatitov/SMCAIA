# Searcher of Methodology for Conducting an AI Assessment

## Запуск

Python 3.11. Если файла `.env` нет, скопируйте [`.env.example`](.env.example) в `.env`.

### Python

Подготовка окружения и запуск в PowerShell:

```powershell
python -m venv .venv-win
.\.venv-win\Scripts\Activate.ps1
python -m pip install -r requirements.txt
#DEV=false
python src/main.py
#DEV=true
python src/main.py search
#or
python src/main.py metadata 
python src/main.py fulltext
python src/main.py compile
python src/main.py cluster
```

### Docker Compose

```powershell
docker compose run --rm --build searcher
```

При `DEV=false` все этапы выполняются по порядку. При `DEV=true` команда запуска выполняет один этап:

## Тесты

Тесты работают без сети и используют временные файлы.

```powershell
python -m unittest
```

## Этапы обработки

| Этап | Команда Python | Обработка и результат |
|---|---|---|
| 1. Метаданные | `python src/main.py metadata` | Поиск по [search.json](public/search.json), удаление повторов по DOI или заголовку, проверка заголовка и аннотации. Карточки в `data/search/metadata`. |
| 2. Полные тексты | `python src/main.py fulltext` | Загрузка PDF, проверка ключевых слов в основном тексте, удаление повторов. PDF в `data/search/fulltext`. |
| 3. Кодирование | `python src/main.py compile` | По [compile.json](public/compile.json) выбираются цитаты и формируются библиографические записи. TXT в `data/compile/quote` и `data/compile/reference`. |
| 4. Группировка | `python src/main.py cluster` | Распределение по ключевым словам из [cluster.json](public/cluster.json) и кластеризация текстов. CSV в `data/cluster`. |

### Диаграммы

Этап `cluster` сохраняет `counts.svg` в каждом каталоге с CSV: по оси X — имена групп, по оси Y — число уникальных статей по `id`. Одна статья может входить в несколько групп. Пересборка по готовым CSV: `python -m src.utils.counts`.

### Сходство статей

Этап `cluster` сохраняет рядом с каждым CSV файл `<группа>.svg` с блоками статей по кластерам. Косинусное сходство векторов Doc2Vec вычисляется по формуле (1).

$$
\cos(\mathbf{x}, \mathbf{y}) = \frac{\mathbf{x}\cdot\mathbf{y}}{\lVert\mathbf{x}\rVert\ \lVert\mathbf{y}\rVert}, \tag{1}
$$

где $\mathbf{x}$ и $\mathbf{y}$ — векторы сравниваемых статей. На диагонали стоит прочерк, для одной статьи сравнение не выполняется. Пересборка без переобучения: `python -m src.utils.cluster`.

### Кластеризация и дендрограмма

Имя CSV задаёт группу по ключевым словам; одна статья может входить в несколько файлов.

**1. Очистка.** Удаляются повторяющиеся колонтитулы, URL, DOI, адреса почты, односимвольные слова, числа и английские стоп-слова; Unicode и регистр нормализуются. Текст делится на фрагменты по 5000 слов с общим идентификатором статьи; ключевые слова ищутся в исходном тексте.

**2. Векторизация.** Doc2Vec PV-DM обучается на всей выборке, размер вектора 64, 20 эпох. Каждый вектор нормируется к единичной длине по формуле (2).

$$
\mathbf{v} = \frac{\mathbf{v}_0}{\lVert\mathbf{v}_0\rVert_2}, \tag{2}
$$

где $\mathbf{v}_0$ — вектор Doc2Vec, а $\lVert\cdot\rVert_2$ — евклидова норма.

**3. Кластеризация.** Иерархическая кластеризация методом Уорда по евклидову расстоянию. На каждом шаге объединяются кластеры $A$ и $B$ с минимальным приростом суммы квадратов расстояний до центров по формуле (3).

$$
\Delta(A, B) = \frac{|A|\ |B|}{|A| + |B|}\ \lVert\boldsymbol{\mu}_A - \boldsymbol{\mu}_B\rVert^2, \tag{3}
$$

где $|A|$ и $|B|$ — число статей в кластерах, а $\boldsymbol{\mu}_A$ и $\boldsymbol{\mu}_B$ — их центры (средние векторов). Высота объединения в дендрограмме равна расстоянию (4).

$$
h(A, B) = \sqrt{2\ \Delta(A, B)} = \sqrt{\frac{2\ |A|\ |B|}{|A| + |B|}}\ \lVert\boldsymbol{\mu}_A - \boldsymbol{\mu}_B\rVert. \tag{4}
$$

**4. Выбор среза.** Диапазон числа кластеров задают `MIN_CLUSTERS` и `MAX_CLUSTERS` из `.env`; проверяются $k$ от $K_{\min}$ до $k_{\max}$, где

$$
k_{\max} = \min\left(K_{\max},\ \left\lfloor \frac{n}{m} \right\rfloor,\ n - 1\right), \tag{5}
$$

$K_{\min}$ и $K_{\max}$ — значения `MIN_CLUSTERS` и `MAX_CLUSTERS`, $m$ — значение `MIN_CLUSTER_SIZE`, $n$ — число статей. Срезы, где хотя бы один кластер меньше `MIN_CLUSTER_SIZE`, отбрасываются. Косинусное расстояние для силуэта вычисляется по формуле (6).

$$
d_{\cos}(\mathbf{x}, \mathbf{y}) = 1 - \frac{\mathbf{x}\cdot\mathbf{y}}{\lVert\mathbf{x}\rVert\ \lVert\mathbf{y}\rVert}. \tag{6}
$$

Коэффициент силуэта статьи $i$ вычисляется по формуле (7), а средний коэффициент силуэта среза — по формуле (8).

$$
s_i = \frac{b_i - a_i}{\max(a_i, b_i)} \text{ при } |C_i| > 1, \qquad s_i = 0 \text{ при } |C_i| = 1, \tag{7}
$$

$$
S(k) = \frac{1}{n}\sum_{i=1}^{n} s_i, \tag{8}
$$

где $a_i$ — среднее косинусное расстояние от статьи $i$ до остальных статей её кластера $C_i$, а $b_i$ — минимальное среднее косинусное расстояние от статьи $i$ до статей другого кластера.

**5. Выбор среза.** Выбирается срез с максимальным средним силуэтом, при равенстве — меньшее число кластеров:

$$
k^* = \min \arg\max_{k_{\min} \le k \le k_{\max}} S(k), \tag{9}
$$

где $k_{\min} = K_{\min}$. Если допустимых срезов нет, все статьи остаются одной группой (`silhouette: null`). Дендрограмма показывает порядок и высоту объединений $h(A, B)$; номер статьи совпадает со столбцом `cluster` во всех CSV прогона.

Номер кластера не задаёт тему или оценку качества; после переобучения меняются номера и состав кластеров.

## Публичные API и ключи

Для включения источника укажите его HTTPS-адрес в `.env`. Для отключения оставьте адрес пустым, например `OPENALEX_URL=""`, или удалите строку с адресом. Ключ можно сохранить. Для поиска нужен хотя бы один активный источник.

| № | Источник | API | Получение ключа |
|---|---|---|---|
| 1 | arXiv | [Query](https://export.arxiv.org/api/query) | Не требуется |
| 2 | Crossref | [Works](https://api.crossref.org/works) | Не требуется |
| 3 | OpenAlex | [Works](https://api.openalex.org/works) | Необязателен. Войти в [Settings → API key](https://openalex.org/settings/api-key) и нажать Copy. |
| 4 | Europe PMC | [Search](https://www.ebi.ac.uk/europepmc/webservices/rest/search) | Не требуется |

```dotenv
ARXIV_URL="https://export.arxiv.org/api/query"
CROSSREF_URL="https://api.crossref.org/works"
OPENALEX_URL="https://api.openalex.org/works"
OPENALEX_KEY=""
EUROPEPMC_URL="https://www.ebi.ac.uk/europepmc/webservices/rest/search"
```

### Получение PDF через PubMed Central (PMC)

На этапе `metadata` Europe PMC ищет статьи по ключевым словам. На этапе `fulltext` класс [PMC](src/source/pmc.py) помогает скачать открытый PDF уже найденной статьи.

Если прямых ссылок нет или по ним не удалось получить текст, парсер передаёт DOI статьи в [PMC ID Converter](https://pmc.ncbi.nlm.nih.gov/tools/idconv/). По полученному идентификатору PMCID парсер формирует ссылку на первую версию PDF в открытом хранилище PMC и пробует скачать файл. Наличие PMCID не гарантирует доступность PDF.

Для обращения к PMC отдельный ключ не требуется. Отключение `EUROPEPMC_URL` влияет только на поиск по ключевым словам.

## Период поиска

Задайте обе даты в формате `ГГГГ-ММ-ДД`. Обе границы входят в период. Для поиска за один день укажите одинаковые даты.

```dotenv
DATE_FROM=2024-02-15
DATE_TO=2024-04-09
```

Для arXiv используется дата подачи, для Europe PMC — дата первой публикации. При узком периоде часть подходящих работ может остаться за пределами полученной порции записей.

Если источник вернул только год или месяц, парсер учитывает запись при полном вхождении этого года или месяца в период. Записи без даты пропускаются.