# Корректор русского текста

ИИ-агент, который вычитывает русский текст и находит места, звучащие неясно или неестественно: кальки, канцелярит, двусмысленность, неудачный порядок слов, ошибки сочетаемости и управления, неверные деепричастные обороты, тавтологию.

На каждое замечание агент даёт дословную цитату, исправленный вариант, объяснение и серьёзность (🔴 критично, 🟡 заметно, ⚪ мелочь). Кроме того, он ставит тексту общую оценку естественности и может выдать исправленный текст целиком.

## Два способа использования

### 1. Командная строка (Claude API)

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=...

python -m proofreader статья.txt -c "статья в блог"
echo "Подъезжая к станции, у меня слетела шляпа." | python -m proofreader
python -m proofreader письмо.txt -r          # + исправленный текст целиком
python -m proofreader письмо.txt --json      # отчёт в JSON
python -m proofreader текст.txt --effort max # тщательнее, но дороже
```

Из кода:

```python
from proofreader import RussianProofreader

report = RussianProofreader().check(text, context="деловое письмо")
for issue in report.issues:
    print(issue.severity, issue.quote, "→", issue.suggestion)
```

### 2. Субагент Claude Code

Файл `.claude/agents/russian-proofreader.md` — субагент для Claude Code в этом репозитории. Примеры запросов:

> Вычитай docs/intro.md агентом russian-proofreader

> Проверь тексты интерфейса в src/locales/ru.json на естественность

## Как устроено

- `proofreader/prompt.py` — системный промпт: что считать неясностью и неестественностью, правила редактуры.
- `proofreader/agent.py` — запрос к модели `claude-opus-5-5` (адаптивное размышление, структурированный JSON-ответ по схеме). Агент также проверяет, что каждая цитата действительно есть в тексте.
- `proofreader/__main__.py` — CLI.
