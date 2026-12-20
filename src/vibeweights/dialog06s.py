"""Conservative, line-oriented classroom dialogue for a supplied engine."""
import re
import unicodedata

from .phrasing06 import clean, name


class Refused(ValueError):
    """Only explicit classroom guidance is safe to show in a refusal."""


class Dialog:
    def __init__(self, engine):
        self.engine = engine
        self._reset()

    def _reset(self):
        self.state = 'start'
        self.version = None
        self.question = self.lesson = self.form = self.value = None
        self.second = self.second_value = self.event = None

    def _identify(self, text):
        form, lesson = self.engine.identify(text)
        if lesson.action != 'ask' or not lesson.world or not lesson.key or not lesson.kind:
            raise ValueError
        return form, lesson

    def reply(self, line: str) -> str:
        try:
            command = clean(line)
            if not command:
                raise ValueError
            if command in ('abbruch', 'nein'):
                self._reset()
                return 'Verworfen.'
            if self.state != 'start' and self.engine.version() != self.version:
                self._reset()
                return 'Der Stand hat sich geändert. Vorgang verworfen.'
            if self.state == 'start':
                self.version = self.engine.version()
                match = re.fullmatch(r'widerrufe ([1-9][0-9]*)', command)
                if match:
                    self.event = int(match[1])
                    preview = self.engine.preview(self.event)
                    if (not isinstance(preview, str) or not preview.strip() or
                            any(unicodedata.category(c).startswith('C') for c in preview)):
                        raise ValueError
                    self.state = 'withdraw_confirm'
                    return f'{preview} Widerrufen? Ja oder Nein.'
                is_check = command.startswith('prüfe ')
                question = command[6:] if is_check else command
                if not question.endswith('?'):
                    raise ValueError
                self.form, self.lesson = self._identify(question)
                self.question = question
                self.state = 'check_value' if is_check else 'value'
                return 'Welche Antwort gilt? Bitte antworte mit Richtig ist und einem Wort.'
            if self.state in ('value', 'check_value', 'second_value'):
                match = re.fullmatch(r'richtig ist ([^\s.]+)\.?', command)
                if not match:
                    raise ValueError
                value = name(match[1])
                if self.state == 'check_value':
                    result = self.engine.check(self.question, value)
                    if not isinstance(result, bool):
                        raise ValueError
                    self._reset()
                    return 'Prüfung bestanden.' if result else 'Prüfung nicht bestanden.'
                if self.state == 'value':
                    self.value = value
                    self.state = 'scope'
                    return 'Soll nur dieser Fall oder die ganze Frageform gelten? Antworte mit Nur dieser Fall oder Ganze Frageform.'
                self.second_value = value
                self.state = 'topic_confirm'
                return (f'Die ganze Frageform hat eine größere Reichweite. '
                        f'Für „{self.value}“ und „{self.second_value}“ folgt eine unabhängige Gegenprüfung. '
                        'Bei Erfolg den Partner dieser Frageform wechseln? Ja oder Nein.')
            if self.state == 'scope':
                if command == 'nur dieser fall':
                    self.state = 'local_confirm'
                    return (f'Nur diesen Fall für {self.lesson.key} in {self.lesson.world} '
                            f'auf „{self.value}“ setzen? Ja oder Nein.')
                if command == 'ganze frageform':
                    self.state = 'second_question'
                    return 'Bitte stelle eine zweite andere Frage derselben Frageform.'
                raise ValueError
            if self.state == 'second_question':
                if not command.endswith('?'):
                    raise ValueError
                form, lesson = self._identify(command)
                if (form != self.form or lesson.kind != self.lesson.kind or
                        lesson.world == self.lesson.world or lesson.key == self.lesson.key):
                    raise ValueError
                self.second = command
                self.state = 'second_value'
                return 'Welche Antwort gilt für die zweite Frage? Bitte antworte mit Richtig ist und einem Wort.'
            if command != 'ja':
                raise ValueError
            if self.state == 'local_confirm':
                event = self.engine.local(self.question, self.value, self.version)
            elif self.state == 'topic_confirm':
                event = self.engine.topic([(self.question, self.value),
                                           (self.second, self.second_value)], self.version)
            elif self.state == 'withdraw_confirm':
                event = self.engine.withdraw(self.event, self.version)
            else:
                raise ValueError
            if not isinstance(event, int) or isinstance(event, bool) or event <= 0:
                raise ValueError
            self._reset()
            return f'Änderung ausgeführt. Ereignis {event}.'
        except Refused as exc:
            self._reset()
            return str(exc) + ' Keine Änderung.'
        except ValueError:
            self._reset()
            return 'Ungültige Eingabe oder Vorgang abgelehnt. Vorgang verworfen.'
