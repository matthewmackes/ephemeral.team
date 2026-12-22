# How it is planned to be controlled

MIDI is the standard language music gear uses to send settings and commands. Inside the pedal,
          the NAM player and the 1994 kernel share one internal MIDI line. The USB port links that line
          to a computer. To the computer, the pedal is meant to look like an ordinary MIDI device, with
          one port for each part.

        The desktop app is meant to be the editor and Favorites manager over that link. The private
          build of the app now opens its own MIDI port and can exchange messages with another port.
          The window does not yet manage a pedal over that port. One goal is also to work with
          Sound Quest's Midi Quest, a well-known editor and librarian. That has not been tested. Foot
          controllers and other gear would connect through the computer, or through a small USB MIDI
          host box.
