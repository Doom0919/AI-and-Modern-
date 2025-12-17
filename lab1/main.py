import random

# Өрөөний боломжит онцлогууд
FEATURES = ["food", "bed", "toy", "empty"]

class Dog:
    def __init__(self, lives):
        self.lives = lives
        self.ate = False
        self.empty_count = 0

    def lose_life(self, reason):
        self.lives -= 1
        print(f" Амь хасагдлаа: {reason}, Үлдсэн амь = {self.lives}")
        self.reset_state()

    def reset_state(self):
        self.ate = False
        self.empty_count = 0

def generate_rooms(n, m):
    return [[random.choice(FEATURES) for _ in range(m)] for _ in range(n)]

def visit_room(dog, feature):
    print(f"➡ Өрөөний онцлог: {feature}")

    if feature == "food":
        dog.ate = True
        dog.empty_count = 0
        print("🍖 Нохой хоол идлээ")

    elif feature == "bed":
        dog.empty_count = 0
        if dog.ate:
            dog.lose_life("Хоол идсэний дараа унтсан")
        else:
            print("😴 Унтлаа (аюулгүй)")

    elif feature == "toy":
        dog.empty_count = 0
        if not dog.ate:
            dog.lose_life("Хоол идээгүй байж тоглосон")
        else:
            print("🎾 Тоглолоо")

    elif feature == "empty":
        dog.empty_count += 1
        print("⬜ Хоосон өрөө")
        if dog.empty_count >= 2:
            dog.lose_life("2 дараалсан хоосон өрөө")

def traverse_rooms(rooms, dog):
    rows = len(rooms)
    cols = len(rooms[0])

    for i in range(rows):
        # тэгш мөр → зүүнээс баруун
        if i % 2 == 0:
            for j in range(cols):
                if dog.lives <= 0:
                    return
                visit_room(dog, rooms[i][j])
        # сондгой мөр → баруунаас зүүн
        else:
            for j in range(cols - 1, -1, -1):
                if dog.lives <= 0:
                    return
                visit_room(dog, rooms[i][j])

def main():
    n, m = 3, 4      # матрицын хэмжээ
    k = 3            # нохойны амь

    dog = Dog(k)

    round_count = 1
    while dog.lives > 0:
        print(f"\n🔁 {round_count}-р тойрог эхэллээ")
        rooms = generate_rooms(n, m)

        for row in rooms:
            print(row)

        traverse_rooms(rooms, dog)
        round_count += 1

    print("\n🐕 Нохойны бүх амь дууслаа. Тоглоом дуусав.")

if __name__ == "__main__":
    main()
