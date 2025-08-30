from time import monotonic


class Timer:
    def __init__(self):
        self.timer = None
        self.start = None

    def create_timer(self, seconds):
        self.timer = seconds
        self.start = monotonic()

    def check_timer(self):
        if not self.timer:
            return True

        return self.timer < monotonic() - self.start