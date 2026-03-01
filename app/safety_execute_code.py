def execute_code_sandbox(code: str):
    # Ограничиваем доступ к глобальным и локальным переменным
    safe_globals = {"__builtins__": {"print": print, "len": len, "range": range}}
    safe_locals = {}

    output = []

    # Переопределяем print, чтобы собирать вывод
    def safe_print(*args, **kwargs):
        output.append(" ".join(map(str, args)))

    safe_globals['print'] = safe_print

    try:
        exec(code, safe_globals, safe_locals)
        status = "success"
    except Exception as e:
        output.append(f"Error: {e}")
        status = "failure"

    return status, "\n".join(output)