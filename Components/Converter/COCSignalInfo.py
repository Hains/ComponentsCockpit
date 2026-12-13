# Copyright (C) 2018-2026 by xcentaurix
# License: GNU General Public License v3.0


from Components.config import config
from Components.Element import cached
from Components.Converter.Converter import Converter


class COCSignalInfo(Converter):
    """The signal of the tuner in one line: "SNR: 14.2 dB  •  AGC: 70%  •  BER: 0".

    The SNR is in dB, or in percent if the tuner gives no dB value or the user has
    swapped the two on the OSD. A value the tuner does not give is left out; with
    none at all (IPTV, a recording) the text is empty.

    Source: session.FrontendStatus. No arguments.
    """

    SEPARATOR = "  •  "

    @staticmethod
    def percent(value):
        return f"{value * 100 // 65535}%"

    def getSNR(self):
        snr, snr_db = self.source.snr, self.source.snr_db
        if snr_db is not None and not config.usage.swap_snr_on_osd.value:
            return f"{snr_db / 100:.1f} dB"
        return None if snr is None else self.percent(snr)

    @cached
    def getText(self):
        agc, ber = self.source.agc, self.source.ber
        values = (
            ("SNR", self.getSNR()),
            ("AGC", None if agc is None else self.percent(agc)),
            ("BER", None if ber is None else str(ber)),
        )
        return self.SEPARATOR.join(f"{name}: {value}" for name, value in values if value is not None)

    text = property(getText)
