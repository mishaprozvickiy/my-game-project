import pygame


class Sound:
    def __init__(self):
        self.sounds = self.get_sounds()
        self.hunt_sound = "sounds/hunt.mp3"
        self.first_hunt_sound = pygame.mixer.Sound("sounds/start_hunt.mp3")
        self.sound_index = None
        self.sounds_number = len(self.sounds)
        self.sound_cooldown = 0
        self.cooldown = 100
        self.start_sound_with_queue()

    def new_sound(self):
        pygame.mixer.music.queue(self.sounds[self.sound_index])
        self.sound_index = (self.sound_index + 1) % self.sounds_number

    def start_hunt_sound(self):
        pygame.mixer.music.load(self.hunt_sound)
        pygame.mixer.music.play()

    def start_full_hunt_sound(self):
        pygame.mixer.Channel(0).play(self.first_hunt_sound)
        self.start_hunt_sound()

    def fill_queue(self):
        pygame.mixer.music.load(self.sounds[0])
        pygame.mixer.music.queue(self.sounds[1])

    def start_sound_with_queue(self):
        self.fill_queue()
        pygame.mixer.music.play()
        self.sound_index = 2

    def decrease_sound_cooldown(self):
        self.sound_cooldown = max(0, self.sound_cooldown - 1)

    def change_sounds(self, start_hunt_flag, end_hunt_flag):
        self.decrease_sound_cooldown()

        if self.sound_cooldown:
            if start_hunt_flag:
                self.start_hunt_sound()

        else:
            if start_hunt_flag:
                self.start_full_hunt_sound()
                self.sound_cooldown = self.cooldown

        if end_hunt_flag:
            self.start_sound_with_queue()
            self.sound_cooldown = self.cooldown

    @staticmethod
    def get_sounds():
        sounds = []

        for i in range(1, 6):
            sounds.append(f"sounds/sound{i}.mp3")

        return sounds