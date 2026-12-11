import sys
import activation_script  # noqa: F401 - регистрирует url_hook в sys.path_hooks


def main():
    server_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"

    print("1. Пробуем импорт до добавления URL в sys.path:")
    try:
        import myremotemodule  # noqa: F401
    except ModuleNotFoundError as err:
        print(f"Ожидаемая ошибка: {err}\n")

    print("2. Проверяем обработку недоступного хоста:")
    sys.path.append("http://127.0.0.1:9999")
    try:
        import nonexistent_mod  # noqa: F401
    except ModuleNotFoundError as err:
        print(f"Импорт не упал с необработанным исключением: {err}\n")

    print(f"3. Добавляем сервер ({server_url}) и импортируем myremotemodule:")
    sys.path.append(server_url)
    import myremotemodule

    print("Источник модуля:", myremotemodule.__spec__.origin)
    myremotemodule.myfoo()
    print()

    print("4. Импортируем собственный пакет weatherpkg с подмодулями:")
    import weatherpkg
    from weatherpkg.formatter import kelvin_to_celsius

    print("Источник пакета:", weatherpkg.__spec__.origin)
    print("Пути подмодулей:", weatherpkg.__path__)
    print("273.15 K ->", kelvin_to_celsius(273.15), "C")
    print("295.0 K ->", kelvin_to_celsius(295.0), "C")
    print()

    demo_data = weatherpkg.get_demo_weather("Санкт-Петербург")
    print(weatherpkg.format_weather(demo_data))


if __name__ == "__main__":
    main()
