# Лабораторная работа 1. Удаленный импорт

Автор: Даниил Шарманов

## Что сделано

В работе реализован механизм удаленного импорта модулей и пакетов Python по HTTP/HTTPS через `sys.path_hooks`.

Что вошло в реализацию:
- базовая схема из `URLFinder`, `URLLoader` и `url_hook`;
- переход с `urllib.request.urlopen` на библиотеку `requests`;
- обработка ошибок сети (`requests.RequestException`), если сервер недоступен или вернул ошибку, хук выводит сообщение и кидает `ImportError`, чтобы не ломать обычный импорт;
- загрузка полноценных пакетов с подмодулями (`is_package=True` в `spec_from_loader` и заполнение `spec.submodule_search_locations`), а не только отдельных `.py` файлов;
- добавлен свой небольшой пакет `weatherpkg` (работа с данными погоды OpenWeather + тестовые данные для проверки без ключа) и проверен его удаленный импорт вместе с относительными импортами внутри `__init__.py`.

## Структура проекта

- `activation_script.py` - реализация `URLLoader`, `URLFinder` и `url_hook`, регистрация хука в `sys.path_hooks`.
- `demo.py` - скрипт, который по шагам проверяет импорт до добавления URL, недоступный хост, загрузку `myremotemodule` и пакета `weatherpkg`.
- `rootserver/myremotemodule.py` - тестовый модуль с функцией `myfoo()`.
- `rootserver/weatherpkg/` - свой пакет (`__init__.py`, `client.py`, `formatter.py`).
- `requirements.txt` - зависимости (`requests`).

## Как запустить

Установить зависимости:

```bash
pip install -r requirements.txt
```

В первом терминале поднять локальный HTTP-сервер из папки `rootserver`:

```bash
cd rootserver
python -m http.server 8080
```

(По умолчанию можно и без порта, тогда будет `8000`, но на Windows порт `8000` часто занят системными службами, поэтому запускал на `8080`.)

### Проверка через интерактивный режим

Во втором терминале из корня проекта:

```bash
python -i activation_script.py
```

Дальше в интерпретаторе:

```python
>>> import myremotemodule
ModuleNotFoundError: No module named 'myremotemodule'

>>> sys.path.append("http://localhost:8080")
>>> import myremotemodule
>>> myremotemodule.myfoo()
Даниил Шарманов's module is imported

>>> import weatherpkg
>>> data = weatherpkg.get_demo_weather("Санкт-Петербург")
>>> print(weatherpkg.format_weather(data))
```

### Проверка через `demo.py`

```bash
python demo.py http://localhost:8080
```

Пример вывода:

```text
1. Пробуем импорт до добавления URL в sys.path:
Ожидаемая ошибка: No module named 'myremotemodule'

2. Проверяем обработку недоступного хоста:
Хост недоступен (http://127.0.0.1:9999): HTTPConnectionPool(host='127.0.0.1', port=9999): Max retries exceeded with url: / ...
Импорт не упал с необработанным исключением: No module named 'nonexistent_mod'

3. Добавляем сервер (http://localhost:8080) и импортируем myremotemodule:
Источник модуля: http://localhost:8080/myremotemodule.py
Даниил Шарманов's module is imported

4. Импортируем собственный пакет weatherpkg с подмодулями:
Источник пакета: http://localhost:8080/weatherpkg/__init__.py
Пути подмодулей: ['http://localhost:8080/weatherpkg']
273.15 K -> 0.0 C
295.0 K -> 21.9 C

Город: Санкт-Петербург
Температура: -3.2 C (ощущается как -7.5 C)
Влажность: 84%
Описание: пасмурно, небольшой снег
```

В логах сервера видно, что сначала запрашивается корневой список, потом проверяется `weatherpkg/__init__.py`, а при импорте пакета автоматически подтягиваются `client.py` и `formatter.py`:

```text
"GET / HTTP/1.1" 200 -
"HEAD /weatherpkg/__init__.py HTTP/1.1" 200 -
"GET /myremotemodule.py HTTP/1.1" 200 -
"GET /weatherpkg/__init__.py HTTP/1.1" 200 -
"GET /weatherpkg HTTP/1.1" 301 -
"GET /weatherpkg/ HTTP/1.1" 200 -
"GET /weatherpkg/client.py HTTP/1.1" 200 -
"GET /weatherpkg/formatter.py HTTP/1.1" 200 -
```

## Проверка с внешнего хостинга

Если выложить содержимое `rootserver` на внешний хостинг (например Repl.it или GitHub Pages с `index.html`, где есть ссылки на `.py` файлы и папку пакета), достаточно передать URL этого хостинга в `sys.path.append("https://...")` или аргументом в `demo.py`:

```bash
python demo.py https://example.github.io/remote-repo
```

## Скриншоты

![Запущенный локальный сервер](screenshots/server.png)
![Интерактивная проверка удаленного импорта](screenshots/interactive.png)
![Запуск demo.py с пакетом weatherpkg](screenshots/demo.png)
