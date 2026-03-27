from app.plugin_registry import build_default_registry
from app.shell import build_shell


def main():
    registry = build_default_registry()
    shell = build_shell(registry)
    shell.mainloop()


if __name__ == "__main__":
    main()
