# How it is planned to be controlled

MIDI is the standard language music gear uses to send settings and commands. Inside the pedal,
          the NAM player and the 1994 kernel share one internal MIDI line. The USB port links that line
          to a computer. To the computer, the pedal is meant to look like an ordinary MIDI device, with
          one port for each part.

        Editor programs on the computer could then load and save sounds. One goal is to work with
          Sound Quest's Midi Quest, a well-known editor and librarian. That has not been tested. Foot
          controllers and other gear would connect through the computer, or through a small USB MIDI
          host box.
