# What the current shells add

These belong to the private test build around the kernel. They are not
        features of the kernel itself, and they are not a public release.

      
        
          
            One desktop app
            One window named 1994 by Ephemeral. The side bar holds the views, the program
              list and the commands. The views are Parameters, Flow, Curves, Patches and System.
              Undo, Redo, Bypass, Tap, Compare, Import and Export sit at the bottom of the bar.
              The list can be searched and grouped by sound type or by bank.
          

          
            Display band
            A two-line display sits above the views. Beside it, or folded away, are the
              input and output meters, ADJUST and Mix. The display shows the program, or the
              parameter last touched and its value.
          

          
            1994 BIOS
            The app starts on the included BIOS. The BIOS lists six programs of its own:
              Bright Plate, Dark Plate, Long Plate, Short Plate, Snug Chamber and Wide Chamber.
              None of the BIOS algorithms play yet. Those programs are listed and marked as not
              yet in the BIOS.
          

          
            Loaded ROM
            A ROM image the user supplies can be loaded. No ROM comes with 1994. With a ROM
              loaded, the app lists that image's programs, the native engine plays them, and a
              Front panel view runs that ROM with its own display, buttons and knobs. That view
              is far slower than a hardware unit, and it has no audio of its own.
          

          
            Parameters, Flow, Curves and Patches
            Parameters lists every field with a slider and a number. Flow draws the signal
              path; a block can be opened and edited. Curves plots reverb time against frequency.
              Patches lists each source, destination, points and the value now.
          

          
            System
            Audio status, Patch Update, program-list grouping, and the keys and footswitches.
              Patch Update is Immediate by default: a program just loaded takes each controller's
              position at once. Delayed keeps the stored values until a controller moves.
          

          
            Live player and renderer
            A terminal player for one program, and a renderer that writes a WAV file, with an
              optional tail so the reverb can ring out. The window plays stereo audio when it is
              built with live audio.
          

          
            LV2 and VST3 plugins
            Stereo in and out. Controls: Program, Mix, Bypass, and eight edit controls for
              decay, bass decay, size, pre-delay, high cut, diffusion, spin and reverb level. A
              program change takes about a second. The VST3 plugin has the same controls and no
              window of its own.
          

          
            Program files
            The app imports and exports one program as a SysEx file. 128 Favorite files can
              be installed.
          

          
            MIDI port
            The private build opens its own MIDI port, lists the other ports, and can connect
              to a chosen device. Two ports have exchanged program change, controllers, notes,
              clock and a System Exclusive message. The window does not yet drive the engine from
              incoming MIDI, and it does not yet answer as a unit from the engine's state.
          

          
            Rate and platform
            The current app and plugins run at 48 kHz, on 64-bit x86 Linux. The kernel's
              control arithmetic can take 44.1 kHz. There is no ARM64 desktop app yet.
