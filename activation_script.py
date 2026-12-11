import re
import sys
from importlib.abc import PathEntryFinder
from importlib.util import spec_from_loader

import requests

REQUEST_TIMEOUT = 5


class URLLoader:
    def create_module(self, target):
        return None

    def exec_module(self, module):
        origin = module.__spec__.origin
        try:
            response = requests.get(origin, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
        except requests.RequestException as err:
            raise ImportError(f"Ошибка загрузки {origin}: {err}") from err

        source = response.content.decode("utf-8")
        code = compile(source, origin, mode="exec")
        exec(code, module.__dict__)


class URLFinder(PathEntryFinder):
    def __init__(self, url, available, packages=None):
        self.url = url.rstrip("/")
        self.available = set(available)
        self.packages = set(packages or ())

    def find_spec(self, fullname, target=None):
        # Для подмодулей (например weatherpkg.client) берем последнюю часть имени
        name = fullname.rpartition(".")[2]

        if name in self.packages:
            origin = f"{self.url}/{name}/__init__.py"
            loader = URLLoader()
            spec = spec_from_loader(fullname, loader, origin=origin, is_package=True)
            spec.submodule_search_locations = [f"{self.url}/{name}"]
            return spec

        if name in self.available:
            origin = f"{self.url}/{name}.py"
            loader = URLLoader()
            return spec_from_loader(fullname, loader, origin=origin)

        return None


def _is_package_dir(base_url, dirname):
    init_url = f"{base_url}/{dirname}/__init__.py"
    try:
        resp = requests.head(init_url, timeout=REQUEST_TIMEOUT, allow_redirects=True)
        if resp.status_code == 405:
            resp = requests.get(init_url, timeout=REQUEST_TIMEOUT)
        return resp.status_code == 200
    except requests.RequestException:
        return False


def url_hook(some_str):
    if not some_str.startswith(("http://", "https://")):
        raise ImportError

    base_url = some_str.rstrip("/")
    try:
        response = requests.get(base_url, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
    except requests.RequestException as err:
        print(f"Хост недоступен ({some_str}): {err}")
        raise ImportError(f"Не удалось подключиться к {some_str}") from err

    data = response.content.decode("utf-8", errors="replace")

    filenames = re.findall(r"[a-zA-Z_][a-zA-Z0-9_]*\.py", data)
    modnames = {name[:-3] for name in filenames}

    dirnames = re.findall(r'href="([a-zA-Z_][a-zA-Z0-9_]*)/"', data)
    packages = set()
    for dirname in set(dirnames):
        if dirname != "__pycache__" and _is_package_dir(base_url, dirname):
            packages.add(dirname)

    return URLFinder(base_url, modnames, packages)


if url_hook not in sys.path_hooks:
    sys.path_hooks.append(url_hook)

if __name__ == "__main__":
    print("url_hook добавлен в sys.path_hooks")
