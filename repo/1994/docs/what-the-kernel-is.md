# What the kernel is

The 1994 kernel is the sound engine. It takes stereo samples in Q1.23 fixed point,
          runs a voice section and a reverb section, and returns stereo samples. It is written
          in portable C99, uses integers only, and keeps its state in the caller. The same kernel
          is meant to run in the plugin, the app and, later, the pedal.

        Every algorithm pairs a voice section, for delays and movement, with a stereo reverb.
          Delay, chorus and flanging come from that voice section. There is no separate effect
          called delay and none called flanger.
