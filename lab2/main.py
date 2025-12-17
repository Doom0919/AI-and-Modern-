"""
Лабораторийн ажил 2 - Агент загварууд
Vacuum Cleaner (Тоос сорогч) орчин дээр янз бүрийн агентуудыг хэрэгжүүлэх
"""

import random

# ============================================================================
# ҮНДСЭН КЛАССУУД
# ============================================================================

class Environment:
    """Орчны үндсэн класс - Тоос сорогч орчин"""
    
    def __init__(self):
        # Байршлууд: A ба B
        self.locations = {'A': 'Dirty', 'B': 'Dirty'}
        self.agent_location = 'A'
        self.performance = 0  # Гүйцэтгэлийн оноо
        self.steps = 0
        
    def get_percept(self):
        """Агентын мэдрэх ойлголт: (байршил, төлөв)"""
        return (self.agent_location, self.locations[self.agent_location])
    
    def execute_action(self, action):
        """Үйлдлийг гүйцэтгэх"""
        self.steps += 1
        
        if action == 'Suck':
            if self.locations[self.agent_location] == 'Dirty':
                self.locations[self.agent_location] = 'Clean'
                self.performance += 10  # Цэвэрлэсэнд +10 оноо
                print(f"   ✓ Байршил {self.agent_location}-г цэвэрлэлээ!")
            else:
                print(f"   ○ Байршил {self.agent_location} аль хэдийн цэвэр байна")
                
        elif action == 'Left':
            if self.agent_location == 'B':
                self.agent_location = 'A'
                self.performance -= 1  # Хөдөлгөөнд -1 оноо
                print(f"   ← Зүүн тийш хөдөллөө (B → A)")
            else:
                print(f"   ✗ Зүүн тийш хөдөлж чадахгүй")
                
        elif action == 'Right':
            if self.agent_location == 'A':
                self.agent_location = 'B'
                self.performance -= 1  # Хөдөлгөөнд -1 оноо
                print(f"   → Баруун тийш хөдөллөө (A → B)")
            else:
                print(f"   ✗ Баруун тийш хөдөлж чадахгүй")
                
        elif action == 'NoOp':
            print(f"   - Юу ч хийхгүй")
            
    def is_clean(self):
        """Бүх байршил цэвэр эсэхийг шалгах"""
        return all(status == 'Clean' for status in self.locations.values())
    
    def display_state(self):
        """Орчны төлөвийг харуулах"""
        print(f"\n{'='*60}")
        print(f"Алхам #{self.steps} | Гүйцэтгэл: {self.performance} оноо")
        print(f"{'='*60}")
        for loc in ['A', 'B']:
            status = '🟢 Цэвэр' if self.locations[loc] == 'Clean' else '🔴 Бохир'
            marker = ' 🤖' if loc == self.agent_location else ''
            print(f"Байршил {loc}: {status}{marker}")
        print(f"{'='*60}")


# ============================================================================
# 1. RANDOM AGENT (Санамсаргүй агент)
# ============================================================================

class RandomAgent:
    """
    Санамсаргүй агент - орчны буулгалтыг үл тоомсорлож,
    санамсаргүй байдлаар үйлдлийг сонгодог
    """
    
    def __init__(self):
        self.name = "Random Agent"
        self.actions = ['Right', 'Left', 'Suck', 'NoOp']
        
    def decide_action(self, percept):
        """Санамсаргүй үйлдэл сонгох (ойлголтоос үл хамаарна)"""
        action = random.choice(self.actions)
        return action


# ============================================================================
# 2. SIMPLE REFLEX AGENT (Энгийн рефлексийн агент)
# ============================================================================

class SimpleReflexAgent:
    """
    Энгийн рефлексийн агент - зөвхөн одоогийн ойлголт дээр үндэслэнэ
    Хэрэв бохир → Сор
    Хэрэв A-д цэвэр → Баруун
    Хэрэв B-д цэвэр → Зүүн
    """
    
    def __init__(self):
        self.name = "Simple Reflex Agent"
        
    def decide_action(self, percept):
        """Одоогийн ойлголт дээр үндэслэн үйлдэл сонгох"""
        location, status = percept
        
        # Дүрэм дагасан шийдвэр
        if status == 'Dirty':
            return 'Suck'
        elif location == 'A':
            return 'Right'
        elif location == 'B':
            return 'Left'
        else:
            return 'NoOp'


# ============================================================================
# 3. MODEL-BASED REFLEX AGENT (Загварт суурилсан рефлексийн агент)
# ============================================================================

class ModelBasedReflexAgent:
    """
    Загварт суурилсан рефлексийн агент - дотоод төлвийг хадгална
    Орчны загварыг санаж, илүү ухаалаг шийдвэр гаргана
    """
    
    def __init__(self):
        self.name = "Model-Based Reflex Agent"
        # Дотоод загвар - орчны төлвийн санах ой
        self.model = {'A': 'Unknown', 'B': 'Unknown'}
        self.current_location = 'A'
        
    def update_model(self, percept):
        """Загварыг шинэчлэх"""
        location, status = percept
        self.current_location = location
        self.model[location] = status
        
    def decide_action(self, percept):
        """Загвар болон ойлголт дээр үндэслэн шийдвэр гаргах"""
        self.update_model(percept)
        
        location, status = percept
        
        # Одоогийн байршил бохир бол цэвэрлэ
        if status == 'Dirty':
            return 'Suck'
        
        # Загварын мэдээлэл ашиглан шийдвэр гаргах
        if location == 'A':
            # B бохир эсвэл тодорхойгүй бол очих
            if self.model['B'] in ['Dirty', 'Unknown']:
                return 'Right'
            else:
                return 'NoOp'  # Бүгд цэвэр
        elif location == 'B':
            # A бохир эсвэл тодорхойгүй бол очих
            if self.model['A'] in ['Dirty', 'Unknown']:
                return 'Left'
            else:
                return 'NoOp'  # Бүгд цэвэр
        
        return 'NoOp'


# ============================================================================
# 4. GOAL-BASED AGENT (Зорилгод суурилсан агент)
# ============================================================================

class GoalBasedAgent:
    """
    Зорилгод суурилсан агент - бүх байршлыг цэвэрлэх зорилготой
    Зорилгодоо хүрэхийн тулд төлөвлөлт хийнэ
    """
    
    def __init__(self):
        self.name = "Goal-Based Agent"
        self.goal = "Clean all locations"  # Зорилго
        self.model = {'A': 'Unknown', 'B': 'Unknown'}
        self.current_location = 'A'
        self.plan = []  # Төлөвлөгөө
        
    def update_model(self, percept):
        """Загварыг шинэчлэх"""
        location, status = percept
        self.current_location = location
        self.model[location] = status
        
    def goal_achieved(self):
        """Зорилгод хүрсэн эсэхийг шалгах"""
        return all(status == 'Clean' for status in self.model.values())
    
    def make_plan(self):
        """Зорилгодоо хүрэхийн тулд төлөвлөлт хийх"""
        self.plan = []
        
        # Одоогийн байршил бохир бол цэвэрлэ
        if self.model[self.current_location] == 'Dirty':
            self.plan.append('Suck')
        
        # Нөгөө байршил шалгах
        other_location = 'B' if self.current_location == 'A' else 'A'
        
        if self.model[other_location] == 'Dirty' or self.model[other_location] == 'Unknown':
            # Нөгөө байршил руу явах
            move = 'Right' if self.current_location == 'A' else 'Left'
            self.plan.append(move)
            self.plan.append('Suck')
        
    def decide_action(self, percept):
        """Зорилго болон төлөвлөлт дээр үндэслэн шийдвэр гаргах"""
        self.update_model(percept)
        
        if self.goal_achieved():
            return 'NoOp'
        
        # Төлөвлөлт хийх
        if not self.plan:
            self.make_plan()
        
        # Төлөвлөгөөний дараагийн үйлдлийг гүйцэтгэх
        if self.plan:
            return self.plan.pop(0)
        
        return 'NoOp'


# ============================================================================
# 5. UTILITY-BASED AGENT (Хэрэглээнд суурилсан агент)
# ============================================================================

class UtilityBasedAgent:
    """
    Хэрэглээнд суурилсан агент - үйлдэл бүрийн хэрэгцээг үнэлж оновчтой сонголт хийнэ
    """
    
    def __init__(self):
        self.name = "Utility-Based Agent"
        self.model = {'A': 'Unknown', 'B': 'Unknown'}
        self.current_location = 'A'
        
    def update_model(self, percept):
        """Загварыг шинэчлэх"""
        location, status = percept
        self.current_location = location
        self.model[location] = status
        
    def utility(self, action):
        """Үйлдлийн хэрэгцээг тооцоолох (utility function)"""
        location, status = self.current_location, self.model[self.current_location]
        
        utility_score = 0
        
        if action == 'Suck':
            if status == 'Dirty':
                utility_score = 100  # Бохир байршлыг цэвэрлэх нь хамгийн өндөр хэрэгцээтэй
            else:
                utility_score = -10  # Цэвэр байршлыг дахин цэвэрлэх нь муу
                
        elif action == 'Right':
            if location == 'A':
                if self.model['B'] == 'Dirty':
                    utility_score = 50  # B бохир байвал очих нь сайн
                elif self.model['B'] == 'Unknown':
                    utility_score = 30  # Тодорхойгүй байвал шалгах
                else:
                    utility_score = -5  # Цэвэр байршил руу очих шаардлагагүй
            else:
                utility_score = -20  # Буруу чиглэл
                
        elif action == 'Left':
            if location == 'B':
                if self.model['A'] == 'Dirty':
                    utility_score = 50  # A бохир байвал очих нь сайн
                elif self.model['A'] == 'Unknown':
                    utility_score = 30  # Тодорхойгүй байвал шалгах
                else:
                    utility_score = -5  # Цэвэр байршил руу очих шаардлагагүй
            else:
                utility_score = -20  # Буруу чиглэл
                
        elif action == 'NoOp':
            if all(status == 'Clean' for status in self.model.values()):
                utility_score = 0  # Бүгд цэвэр бол зөв
            else:
                utility_score = -30  # Ажил хийх ёстой байхад хийхгүй байх нь муу
        
        return utility_score
    
    def decide_action(self, percept):
        """Utility function-г ашиглан хамгийн сайн үйлдлийг сонгох"""
        self.update_model(percept)
        
        # Боломжит үйлдлүүд
        possible_actions = ['Suck', 'Left', 'Right', 'NoOp']
        
        # Үйлдэл бүрийн хэрэгцээг тооцоолох
        utilities = {action: self.utility(action) for action in possible_actions}
        
        # Хамгийн өндөр хэрэгцээтэй үйлдлийг сонгох
        best_action = max(utilities, key=utilities.get)
        
        return best_action


# ============================================================================
# АГЕНТУУДЫГ ТУРШИХ ФУНКЦ
# ============================================================================

def run_agent(agent, max_steps=10):
    """Агентыг орчинд ажиллуулах"""
    print("\n" + "="*60)
    print(f"🤖 {agent.name}")
    print("="*60)
    
    env = Environment()
    
    for step in range(max_steps):
        # Орчны төлөвийг харуулах
        env.display_state()
        
        # Агент ойлголтыг авах
        percept = env.get_percept()
        print(f"\n📍 Агентын ойлголт: {percept}")
        
        # Агент шийдвэр гаргах
        action = agent.decide_action(percept)
        print(f"🎯 Сонгосон үйлдэл: {action}")
        
        # Үйлдлийг гүйцэтгэх
        env.execute_action(action)
        
        # Бүх байршил цэвэр бол зогсоох
        if env.is_clean():
            env.display_state()
            print(f"\n✅ Бүх байршил цэвэрлэгдлээ! Эцсийн оноо: {env.performance}")
            break
    else:
        env.display_state()
        print(f"\n⏱️ Хугацаа дууслаа. Эцсийн оноо: {env.performance}")
    
    return env.performance


# ============================================================================
# ҮНДСЭН ПРОГРАМ
# ============================================================================

def main():
    print("\n" + "="*60)
    print("🤖 АГЕНТ ЗАГВАРУУДЫН ХАРЬЦУУЛАЛТ")
    print("="*60)
    
    agents = [
        RandomAgent(),
        SimpleReflexAgent(),
        ModelBasedReflexAgent(),
        GoalBasedAgent(),
        UtilityBasedAgent()
    ]
    
    results = {}
    
    for agent in agents:
        score = run_agent(agent, max_steps=10)
        results[agent.name] = score
        print("\n" + "-"*60)
    
    # Үр дүнгийн хураангуй
    print("\n" + "="*60)
    print("📊 ЭЦСИЙН ҮР ДҮН")
    print("="*60)
    for agent_name, score in results.items():
        print(f"{agent_name:30s}: {score:3d} оноо")
    print("="*60)
    
    best_agent = max(results, key=results.get)
    print(f"\n🏆 Хамгийн сайн гүйцэтгэл: {best_agent}")


# ============================================================================
# RANDOM AGENT-ИЙН НЭМЭЛТ ЖИШЭЭНҮҮД
# ============================================================================

def demo_random_agent_examples():
    """RandomAgent-ийн янз бүрийн жишээнүүд"""
    
    print("\n" + "="*60)
    print("📚 RANDOM AGENT-ИЙН ЖИШЭЭНҮҮД")
    print("="*60)
    
    # Жишээ 1: Lambda функц ашиглан санамсаргүй сонголт
    print("\n1️⃣ Жишээ 1: Lambda функц ашиглан санамсаргүй сонголт")
    print("-" * 60)
    
    class RandomAgentLambda:
        def __init__(self, actions):
            self.program = lambda percept: random.choice(actions)
    
    print("Вакуум орчноос нэг үйлдлийг санамсаргүй байдлаар сонгоно")
    agent1 = RandomAgentLambda(['Right', 'Left', 'Suck', 'NoOp'])
    
    for i in range(5):
        percept = "Dirty"  # Ойлголт (энэ тохиолдолд хэрэглэгдэхгүй)
        action = agent1.program(percept)
        print(f"   Удаа {i+1}: {action}")
    
    # Жишээ 2: Percept-ээс хамааран санамсаргүй сонголт
    print("\n2️⃣ Жишээ 2: Percept-ээс хамааран хариу үйлдэл")
    print("-" * 60)
    
    class RandomAgentWithPercept:
        def __init__(self):
            pass
        
        def program(self, percept):
            if percept == 'Dirty':
                return random.choice(['Suck', 'Left', 'Right'])
            elif percept == 'Clean':
                return random.choice(['Left', 'Right', 'NoOp'])
            else:
                return 'NoOp'
    
    agent2 = RandomAgentWithPercept()
    print("Percept = 'Dirty' үед:")
    for i in range(3):
        action = agent2.program('Dirty')
        print(f"   Удаа {i+1}: {action}")
    
    print("\nPercept = 'Clean' үед:")
    for i in range(3):
        action = agent2.program('Clean')
        print(f"   Удаа {i+1}: {action}")
    
    # Жишээ 3: Percept-д үндэслэсэн нөхцөлтэй програм
    print("\n3️⃣ Жишээ 3: Нөхцөлтэй програм (санамсаргүй биш)")
    print("-" * 60)
    
    class ConditionalAgent:
        def __init__(self):
            pass
        
        def program(self, percept):
            if percept == 'Dirty':
                action = 'Suck'
            elif percept == 'Right':
                action = 'Left'
            elif percept == 'Left':
                action = 'Right'
            else:
                action = 'NoOp'
            return action
    
    print("Вакуум орчноос нэг үйлдлийг санамсаргүй байдлаар сонгоно")
    agent3 = ConditionalAgent()
    
    test_percepts = ['Dirty', 'Right', 'Left', 'Clean']
    for percept in test_percepts:
        action = agent3.program(percept)
        print(f"   Percept = '{percept}' → Action = '{action}'")
    
    # Жишээ 4: Класс нэмэлт функцтэй
    print("\n4️⃣ Жишээ 4: __init__-д percept дамжуулах")
    print("-" * 60)
    
    class RandomAgentInit:
        def __init__(self, percept):
            def program(percept):
                if percept == 'Dirty':
                    action = 'Suck'
                elif percept == 'Right':
                    action = 'Left'
                elif percept == 'Left':
                    action = 'Right'
                else:
                    action = 'NoOp'
                return action
            self.program = program
            print(f"   Percept = '{percept}' → Action = '{self.program(percept)}'")
    
    print("Вакуум орчноос нэг үйлдлийг санамсаргүй байдлаар сонгоно")
    RandomAgentInit('Dirty')
    RandomAgentInit('Right')
    
    print("\n" + "="*60)


if __name__ == "__main__":
    # Үндсэн програм ажиллуулах
    choice = input("\n1 - Агентуудын харьцуулалт\n2 - Random Agent жишээнүүд\n3 - Бүгдийг ажиллуулах\n\nСонголт: ")
    
    if choice == "1":
        main()
    elif choice == "2":
        demo_random_agent_examples()
    elif choice == "3":
        main()
        demo_random_agent_examples()
    else:
        print("Буруу сонголт!")
