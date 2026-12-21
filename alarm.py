import pygame


class Alarm:

    def __init__(self):

        pygame.mixer.init()

        self.sound = None

        self.active = False

        self.create_sound()


    def create_sound(self):

        import numpy as np

        frequency = 1000

        sample_rate = 44100

        duration = 0.5


        samples = np.arange(

            int(
                sample_rate
                * duration
            )

        )


        wave = (

            0.25
            * np.sin(

                2
                * np.pi
                * frequency
                * samples
                / sample_rate

            )

        )


        wave = (
            wave * 32767
        ).astype(
            np.int16
        )


        stereo = np.column_stack(
            (wave, wave)
        )


        self.sound = (
            pygame.sndarray.make_sound(
                stereo
            )
        )


    def start(self):

        if not self.active:

            self.sound.play(
                loops=-1
            )

            self.active = True


    def stop(self):

        if self.active:

            self.sound.stop()

            self.active = False


    def release(self):

        self.stop()

        pygame.mixer.quit()