"""
Лабораторийн ажил № 2 - Нохой тэжээх агентын орчин (Environment)
Матрикс дүрслэл, хайлтын стратеги, оноо тогтолцоо
"""

import random
from collections import deque

# ============================================================================
# ENVIRONMENT CLASS - ОРЧНЫ КЛАСС
# ============================================================================

class Environment:
    """
    Нохой тэжээх орчин - матрикс дүрслэлтэй
    Өрөөнүүдийг 2D матриксаар дүрсэлнэ
    """
    
    def __init__(self, rows, cols):
        self.rows = rows
        self.cols = cols
        self.grid = []
        self.features = ['food', 'bed', 'toy', 'empty', 'bone']  # Яс нэмсэн
        self.dog_position = (0, 0)  # Нохойн байршил
        self.score = 0  # Оноо
        self.bones_collected = 0  # Цуглуулсан ясны тоо
        self.initialize_grid()
    
    def initialize_grid(self):
        """Орчийг санамсаргүйгээр үүсгэх"""
        self.grid = []
        for i in range(self.rows):
            row = []
            for j in range(self.cols):
                # Яс 15% магадлалтай, хоол 30%, бусад тэнцүү хуваарилна
                rand = random.random()
                if rand < 0.15:
                    feature = 'bone'  # Яс - онооны эх үүсвэр
                elif rand < 0.45:
                    feature = 'food'
                elif rand < 0.65:
                    feature = 'bed'
                elif rand < 0.80:
                    feature = 'toy'
                else:
                    feature = 'empty'
                row.append(feature)
            self.grid.append(row)
    
    def get_feature(self, position):
        """Тухайн байршлын онцлогийг авах"""
        row, col = position
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col]
        return None
    
    def set_feature(self, position, feature):
        """Тухайн байршлын онцлогийг өөрчлөх"""
        row, col = position
        if 0 <= row < self.rows and 0 <= col < self.cols:
            self.grid[row][col] = feature
    
    def move_dog(self, new_position):
        """Нохойг шинэ байршил руу шилжүүлэх"""
        self.dog_position = new_position
    
    def get_neighbors(self, position):
        """Тухайн байршлын хөршүүдийг авах (дээр, доош, зүүн, баруун)"""
        row, col = position
        neighbors = []
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # дээр, доош, зүүн, баруун
        
        for dr, dc in directions:
            new_row, new_col = row + dr, col + dc
            if 0 <= new_row < self.rows and 0 <= new_col < self.cols:
                neighbors.append((new_row, new_col))
        
        return neighbors
    
    def find_bones_bfs(self, start_position):
        """
        BFS (Breadth-First Search) хайлтын алгоритм
        Хамгийн ойрын ясыг олох
        """
        if self.get_feature(start_position) == 'bone':
            return [start_position]
        
        queue = deque([(start_position, [start_position])])
        visited = {start_position}
        
        while queue:
            current, path = queue.popleft()
            
            for neighbor in self.get_neighbors(current):
                if neighbor not in visited:
                    visited.add(neighbor)
                    new_path = path + [neighbor]
                    
                    if self.get_feature(neighbor) == 'bone':
                        return new_path  # Яс олсон, замыг буцаах
                    
                    queue.append((neighbor, new_path))
        
        return None  # Яс олдоонгүй
    
    def find_bones_dfs(self, start_position):
        """
        DFS (Depth-First Search) хайлтын алгоритм
        Яс хайх
        """
        if self.get_feature(start_position) == 'bone':
            return [start_position]
        
        stack = [(start_position, [start_position])]
        visited = {start_position}
        
        while stack:
            current, path = stack.pop()
            
            for neighbor in self.get_neighbors(current):
                if neighbor not in visited:
                    visited.add(neighbor)
                    new_path = path + [neighbor]
                    
                    if self.get_feature(neighbor) == 'bone':
                        return new_path  # Яс олсон
                    
                    stack.append((neighbor, new_path))
        
        return None  # Яс олдоонгүй
    
    def display(self):
        """Орчны төлөвийг харуулах"""
        print("\n" + "="*60)
        print(f"Нохойн байршил: {self.dog_position} | Оноо: {self.score} | Яс: {self.bones_collected}")
        print("="*60)
        
        # Тэмдэглэгээ
        symbols = {
            'food': '🍖',
            'bed': '🛏️',
            'toy': '🎾',
            'empty': '⬜',
            'bone': '🦴'
        }
        
        for i in range(self.rows):
            row_str = ""
            for j in range(self.cols):
                if (i, j) == self.dog_position:
                    row_str += "🐕 "
                else:
                    feature = self.grid[i][j]
                    row_str += symbols.get(feature, '❓') + " "
            print(f"  {row_str}")
        print("="*60)


# ============================================================================
# DOG AGENT CLASS - НОХОЙН АГЕНТ
# ============================================================================

class DogAgent:
    """
    Нохойн агент - орчинд ажилладаг, оноо цуглуулдаг
    """
    
    def __init__(self, lives):
        self.lives = lives
        self.max_lives = lives
        self.ate = False
        self.empty_count = 0
        
    def can_act(self):
        """Нохой үйлдэл хийх боломжтой эсэх"""
        return self.lives > 0
    
    def gain_life(self):
        """Амь нэмэх (хязгаарлалттай)"""
        if self.lives < self.max_lives:
            self.lives += 1
            print("   💚 Амь нэмэгдлээ!")
        else:
            print("   ✓ Амь дүүрэн байна")
    
    def lose_life(self, reason):
        """Амь хасах"""
        self.lives -= 1
        print(f"   💔 Амь хасагдлаа: {reason} (үлдсэн: {self.lives})")
        self.reset_state()
    
    def reset_state(self):
        """Төлөвийг дахин тохируулах"""
        self.ate = False
        self.empty_count = 0
    
    def interact_with_room(self, feature, environment):
        """
        Өрөөтэй харилцах - дүрэм шалгах
        """
        print(f"\n   📍 Онцлог: {feature}")
        
        if feature == 'food':
            self.ate = True
            self.empty_count = 0
            environment.score += 5
            print("   🍖 Хоол идлээ (+5 оноо)")
            
        elif feature == 'bed':
            self.empty_count = 0
            if self.ate:
                self.lose_life("Идсэний дараа унтсан")
                return False
            else:
                environment.score += 2
                print("   😴 Унтлаа (+2 оноо)")
                
        elif feature == 'toy':
            self.empty_count = 0
            if not self.ate:
                self.lose_life("Өлсөж байхдаа тоглосон")
                return False
            else:
                environment.score += 3
                print("   🎾 Тоглолоо (+3 оноо)")
                
        elif feature == 'empty':
            self.empty_count += 1
            print("   ⬜ Хоосон өрөө")
            if self.empty_count >= 2:
                self.lose_life("2 дараалсан хоосон өрөө")
                return False
                
        elif feature == 'bone':
            # Яс олсон - их оноо, амь нэмэх боломж
            self.empty_count = 0
            environment.score += 20
            environment.bones_collected += 1
            print("   🦴 ЯС ОЛСОН! (+20 оноо)")
            
            # 3 яс болгонд амь нэмэх
            if environment.bones_collected % 3 == 0:
                self.gain_life()
            
            # Ясыг авсан болгон хасах
            environment.set_feature(environment.dog_position, 'empty')
        
        return True


# ============================================================================
# ХАЙЛТЫН СТРАТЕГИУД
# ============================================================================

def strategy_bfs_search(environment, dog):
    """
    Стратеги 1: BFS хайлт ашиглан яс хайх
    """
    print("\n🔍 Хайлтын стратеги: BFS (Breadth-First Search)")
    
    path = environment.find_bones_bfs(environment.dog_position)
    
    if path:
        print(f"✓ Яс олдлоо! Зам: {len(path)-1} алхам")
        print(f"  Зам: {' → '.join([str(p) for p in path])}")
        
        # Замаар явах
        for position in path:
            environment.move_dog(position)
            environment.display()
            
            feature = environment.get_feature(position)
            if not dog.interact_with_room(feature, environment):
                return False  # Үхсэн
            
            if not dog.can_act():
                return False
        
        return True
    else:
        print("✗ Яс олдсонгүй")
        return True


def strategy_dfs_search(environment, dog):
    """
    Стратеги 2: DFS хайлт ашиглан яс хайх
    """
    print("\n🔍 Хайлтын стратеги: DFS (Depth-First Search)")
    
    path = environment.find_bones_dfs(environment.dog_position)
    
    if path:
        print(f"✓ Яс олдлоо! Зам: {len(path)-1} алхам")
        print(f"  Зам: {' → '.join([str(p) for p in path])}")
        
        # Замаар явах
        for position in path:
            environment.move_dog(position)
            environment.display()
            
            feature = environment.get_feature(position)
            if not dog.interact_with_room(feature, environment):
                return False  # Үхсэн
            
            if not dog.can_act():
                return False
        
        return True
    else:
        print("✗ Яс олдсонгүй")
        return True


def strategy_traverse_all(environment, dog):
    """
    Стратеги 3: Бүх өрөөгөөр зорчих (зигзаг)
    """
    print("\n🔍 Хайлтын стратеги: Бүх өрөөгөөр зорчих (Zigzag)")
    
    for i in range(environment.rows):
        # Тэгш мөр: зүүнээс баруун
        if i % 2 == 0:
            for j in range(environment.cols):
                environment.move_dog((i, j))
                environment.display()
                
                feature = environment.get_feature((i, j))
                if not dog.interact_with_room(feature, environment):
                    return False
                
                if not dog.can_act():
                    return False
        # Сондгой мөр: баруунаас зүүн
        else:
            for j in range(environment.cols - 1, -1, -1):
                environment.move_dog((i, j))
                environment.display()
                
                feature = environment.get_feature((i, j))
                if not dog.interact_with_room(feature, environment):
                    return False
                
                if not dog.can_act():
                    return False
    
    return True


# ============================================================================
# ҮНДСЭН ПРОГРАМ
# ============================================================================

def main():
    print("\n" + "="*60)
    print("🐕 НОХОЙ ТЭЖЭЭХ АГЕНТ - ОРЧНЫ ЗАГВАР")
    print("="*60)
    
    # Тохиргоо
    rows = int(input("Мөрийн тоо (жишээ: 4): ") or "4")
    cols = int(input("Баганын тоо (жишээ: 5): ") or "5")
    lives = int(input("Нохойн амь (жишээ: 3): ") or "3")
    
    print("\nХайлтын стратеги сонгох:")
    print("1 - BFS (Breadth-First Search) - Өргөнөөр хайх")
    print("2 - DFS (Depth-First Search) - Гүнзгийрүүлж хайх")
    print("3 - Бүх өрөөгөөр зорчих (Zigzag)")
    strategy_choice = input("Сонголт (1-3): ") or "1"
    
    # Орчин үүсгэх
    environment = Environment(rows, cols)
    dog = DogAgent(lives)
    
    # Эхний төлөв
    print("\n📋 ЭХЛЭХ ОРЧИН:")
    environment.display()
    
    # Тоглоом эхлүүлэх
    round_num = 1
    
    while dog.can_act():
        print(f"\n{'='*60}")
        print(f"🎮 ТОЙРОГ #{round_num}")
        print(f"{'='*60}")
        
        # Стратеги дагуу ажиллах
        if strategy_choice == "1":
            success = strategy_bfs_search(environment, dog)
        elif strategy_choice == "2":
            success = strategy_dfs_search(environment, dog)
        else:
            success = strategy_traverse_all(environment, dog)
        
        if not success or not dog.can_act():
            break
        
        # Дараагийн тойрог руу шилжих
        print("\n🔄 Орчныг дахин санамсаргүйгээр үүсгэж байна...")
        environment.initialize_grid()
        environment.dog_position = (0, 0)
        dog.reset_state()
        round_num += 1
        
        input("\nДараагийн тойрог руу шилжихийн тулд Enter дарна уу...")
    
    # Эцсийн үр дүн
    print("\n" + "="*60)
    print("🏁 ТОГЛООМ ДУУСЛАА!")
    print("="*60)
    print(f"Нийт тойрог: {round_num}")
    print(f"Эцсийн оноо: {environment.score}")
    print(f"Цуглуулсан яс: {environment.bones_collected}")
    print(f"Үлдсэн амь: {dog.lives}")
    print("="*60)


if __name__ == "__main__":
    main()
