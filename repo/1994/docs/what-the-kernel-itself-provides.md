# What the kernel itself provides

Stereo sample path
            Two input samples and two voice samples in, four output strobes out, one sample
              at a time. Full scale is Q1.23.
          

          
            Reverb datapath
            A 128-step program resolved from a 768-byte control store, with 262,144 words of
              delay memory. Integer coefficients, saturating accumulator, no heap and no
              floating point.
          

          
            Voice programs
            Five sample routines: the plate family, chorus, resonators, multi-band delay, and
              gliding delays. Plate, chamber, infinite, inverse and hall share the plate-family
              routine. The two resonator algorithms share one routine.
          

          
            Hall core
            A private-build row machine: 128 program rows and 65,536 words of 16-bit delay
              memory. Not part of the public kernel.
          

          
            Control arithmetic
            Decay length and gain, low-band shelf, level, pan, feedback, width, and the
              resonator note word. Sample rate is an argument: 48,000 or 44,100.
          

          
            Spin and hall chorus
            Spin moves the reverb's allpass pairs. The hall chorus crossfades four voices.
              Both write the control store as they run.
          

          
            Program record
            A 435-byte record: algorithm, 12-character name, ten quick-access slots, the
              Adjust start, up to 99 parameters with tempo flags, and up to 10 patches.
          

          
            Patches
            Each patch has a source, a destination and up to 15 points. The kernel evaluates
              the line between those points, including a finer value with seven fraction bits.
          

          
            Patch sources
            147 numbered sources, including MIDI controllers, pitch bend, internal LFO,
              envelopes, switches, foot pedal and Adjust. The kernel stores and evaluates the
              patch. It does not open a MIDI port.
