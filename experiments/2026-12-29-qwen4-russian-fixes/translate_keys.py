"""The measuring scripts write JSON with Russian keys. This is the English for them: redact.py uses it to prepare raw/, count.py to read
the files of a repeat, which are still in Russian. Standard library only."""
KEYS = {"модель": "model", "файл": "file", "файлы": "files", "команда": "command", "начало": "started", "остывание": "cooldown", "было": "before_c", "стало": "after_c", "ждали_с": "waited_s",
        "запуск": "start", "загрузка_с": "load_s", "память_МиБ": "vram_mib", "почему": "why", "журнал": "log_lines", "окно": "window", "вопросы": "requests", "вопрос": "name",
        "уровень": "effort", "конец": "finish_reason", "всего_с": "total_s", "первый_токен_с": "first_token_s", "первое_слово_ответа_с": "first_answer_token_s", "ответ": "answer",
        "размышления": "reasoning", "карта": "gpu", "ватт_среднее": "mean_w", "ватт_пик": "peak_w", "память_пик_МиБ": "peak_vram_mib", "температура_пик": "peak_temp_c", "нашла": "found",
        "документ": "document", "токенов": "tokens", "доля_книги_%": "share_of_book_percent", "знаков": "characters", "карта_за_шаг": "gpu_whole_step", "флаги": "flags",
        "наибольшее_окно": "largest_window", "пробы": "probes", "дата": "date", "процессор": "cpu", "потоков": "threads", "оперативка": "ram", "ядро": "kernel",
        "питание_от_сети": "ac_online", "профиль_питания": "power_profile", "откуда": "source", "байт": "bytes",
        "шаблон_с_флагом_сервера": "prompt_built_with_the_server_flag", "ответы": "answers", "добавка_в_запросе": "extra_in_request", "ток/с": "tokens_per_s", "карта_МиБ": "vram_mib_at_end",
        "сервис": "service", "кусков": "passages", "верные": "right_passages", "номера": "named", "первым": "right_first", "в_трёх": "right_in_three", "прочитано": "prompt_tokens", "сек": "seconds",
        "когда": "at", "зерно": "seed", "система": "system", "просили_токенов": "tokens_asked_for", "токенов_книги": "tokens_of_the_book", "токенов_строки": "tokens_of_the_hidden_line",
        "шаблон_тот_же": "same_prompt_as_with_the_level_in_the_request", "задания": "tasks", "вызовы_верны": "valid_tool_calls", "секунд_на_пять_вопросов": "seconds_for_five_questions", "лучше": "faster"}
STEP_NAMES = {"короткий 1": "short 1", "короткий 2": "short 2", "иголка": "needle", "пересказ": "retelling"}
PHRASES = {"МиБ": "MiB", "сервер вышел с кодом": "server exited with code", "не загрузился за отведённое время": "did not load in time"}
KEEP = {"ответ", "размышления", "шаблон_с_флагом_сервера", "вопрос", "система", "content", "reasoning_content", "arguments", "text", "reasoning"}     # what the model was asked and what it said


def translate(x, key="", count=None):
    """Russian keys and our own service phrases into English; the words of the model stay as they are. An English file passes through unchanged."""
    count = {"keys": 0, "phrases": 0} if count is None else count
    if isinstance(x, dict):
        assert not any(k in KEYS and KEYS[k] in x for k in x), "a translated key is already there"
        count["keys"] += sum(k in KEYS for k in x)
        return {KEYS.get(k, k): translate(v, k, count) for k, v in x.items()}
    if isinstance(x, list):
        return [translate(v, key, count) for v in x]
    if isinstance(x, str) and key == "вопрос" and x in STEP_NAMES:
        count["phrases"] += 1
        return STEP_NAMES[x]
    if isinstance(x, str) and key not in KEEP:
        for a, b in PHRASES.items():
            count["phrases"] += x.count(a)
            x = x.replace(a, b)
    return x
