# What the current shells add

These belong to the private test build around the kernel. They are not
        features of the kernel itself, and they are not a public release.

      
        
          
            Standalone app
            A window that lists the 200 programs, edits the parameter matrix, shows patches,
              and plays stereo audio. Undo, redo, Compare, Bypass and Tap are in the app.
          

          
            Live player and renderer
            A terminal player for one program, and a renderer that writes a WAV file, with an
              optional tail so the reverb can ring out.
          

          
            LV2 plugin
            Stereo in and out. Controls: Program 0 to 199, Mix, Bypass, and eight edit
              controls for decay, bass decay, size, pre-delay, high cut, diffusion, spin and
              reverb level. A program change takes about a second.
          

          
            Program files
            The app imports and exports one program as a SysEx file. 128 Favorite files can
              be installed. The build does not open a MIDI port, and it does not answer program
              change, controllers, clock or dump requests.
          

          
            Meters
            The engine publishes input and output peaks. The app window shows them.
          

          
            Rate and platform
            The current app and plugin run at 48 kHz, on 64-bit x86 Linux. The kernel's
              control arithmetic can take 44.1 kHz. There is no ARM64 build yet.
