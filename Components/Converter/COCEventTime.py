# Copyright (C) 2018-2026 by xcentaurix
# License: GNU General Public License v3.0


from time import localtime, strftime, time
from Components.config import config
from Components.Converter.Poll import Poll
from Components.Element import cached
from Components.Converter.Converter import Converter


def timeRange(begin, duration):
    """The start and the end time of an event in the time format of the box: "20:15 – 21:45"."""
    timeFormat = config.usage.time.short.value
    return f"{strftime(timeFormat, localtime(begin))} – {strftime(timeFormat, localtime(begin + duration))}"


def dateTimeRange(begin, duration):
    """The weekday and the date in front of timeRange(): "Do, 17.12. • 20:15 – 21:45", the weekday in the language of the box. The list of the
    EPG of the Material skin (EpgListSingle of MaterialSkinCockpit) draws the same text."""
    return f"{strftime('%a, %d.%m.', localtime(begin))} • {timeRange(begin, duration)}"


class COCEventTime(Poll, Converter):
    """Elapsed/remaining time of the current EPG event, formatted like
    COCServicePosition (+h:mm:ss, a sign in front, optional Negate), for a
    live stream whose event - not the stream itself - defines the duration.

    Source: any ServiceEvent-like source (e.g. session.Event_Now).
    Types: Position (elapsed), Remaining, Times (elapsed, duration and remaining in
    one line with a dot between them), StartEnd (the start and the end time of the
    event as clock times in the time format of the box, "20:15 – 21:45"), DateStartEnd (the same with the weekday and the
    date in front, "Do, 17.12. • 20:15 – 21:45", the weekday in the language of the box). The last two
    do not depend on the time of day, so they are not polled. Options: Negate, ShowNoSeconds.
    """

    POSITION = 1
    REMAINING = 2
    TIMES = 3
    START_END = 4
    DATE_START_END = 5

    def __init__(self, atype):
        Converter.__init__(self, atype)
        Poll.__init__(self)
        args = atype.split(",")
        atype = args.pop(0)
        self.negate = "Negate" in args
        self.showNoSeconds = "ShowNoSeconds" in args
        if atype == "Position":
            self.type = self.POSITION
        elif atype == "Remaining":
            self.type = self.REMAINING
        elif atype == "Times":
            self.type = self.TIMES
        elif atype == "StartEnd":
            self.type = self.START_END
        elif atype == "DateStartEnd":
            self.type = self.DATE_START_END
        else:
            raise ValueError("COCEventTime: type must be {Position|Remaining|Times|StartEnd|DateStartEnd} with optional arguments {Negate|ShowNoSeconds}")
        self.poll_interval = 1000
        self.poll_enabled = self.type not in (self.START_END, self.DATE_START_END)

    @cached
    def getText(self):
        text = ""
        event = self.source.event
        if event:
            start_time = event.getBeginTime()
            duration = event.getDuration()
            if self.type in (self.START_END, self.DATE_START_END):
                return dateTimeRange(start_time, duration) if self.type == self.DATE_START_END else timeRange(start_time, duration)
            now = int(time())
            if self.type == self.TIMES:
                elapsed = max(0, min(now - start_time, duration))
                digits = max(2, len(str(duration // 60)))  # as many for all as the duration needs: the line keeps its width
                texts = [f"{s // 60:0{digits}d}:{s % 60:02d}" for s in (elapsed, duration, duration - elapsed)]
                return f"+{texts[0]}    •    {texts[1]}    •    -{texts[2]}"
            if self.type == self.REMAINING:
                value = start_time + duration - now
            else:
                value = now - start_time
            value = max(0, min(value, duration))
            if self.negate:
                value = -value
            sign = "-" if value < 0 else "+"
            value = abs(value)
            text = f"{sign}{value // 3600}:{value % 3600 // 60:02d}"
            if not self.showNoSeconds:
                text += f":{value % 60:02d}"
        return text

    text = property(getText)
