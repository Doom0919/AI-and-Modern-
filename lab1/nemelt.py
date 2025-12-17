"""
Лабораторийн ажил 1 - Өгөгдлийн бүтцүүд (ADT)
"""

# ============================================================================
# ДАСГАЛ 1: Stack класс хэрэгжүүлэх
# ============================================================================

class Stack:
    """Стек өгөгдлийн бүтэц (LIFO - Last In First Out)"""
    
    def __init__(self):
        """Стекийг анхдагчлах"""
        self._list = []
    
    def push(self, element):
        """Стек дээр элемент нэмэх"""
        self._list.append(element)
    
    def pop(self):
        """Стекийн дээд элементийг авах ба хасах"""
        if self.is_empty():
            raise IndexError("Стек хоосон байна")
        return self._list.pop()
    
    def top(self):
        """Стекийн дээд элементийг харах (хасахгүй)"""
        if self.is_empty():
            raise IndexError("Стек хоосон байна")
        return self._list[-1]
    
    def __len__(self):
        """Стекийн хэмжээг буцаах"""
        return len(self._list)
    
    def length(self):
        """Стекийн хэмжээг буцаах (нэмэлт арга)"""
        return len(self._list)
    
    def is_empty(self):
        """Стек хоосон эсэхийг шалгах"""
        return len(self._list) == 0
    
    def __str__(self):
        """Стекийг мөр болгон хөрвүүлэх"""
        return 'Stack: ' + str(self._list)


# ============================================================================
# ДАСГАЛ 2: Эрэмбэлсэн дараалал (collections.deque ашиглан)
# ============================================================================

from collections import deque

def insert_sorted(values):
    """
    Өгөгдсөн утгуудыг зөв эрэмбэлсэн дараалал байхаар оруулах
    
    Args:
        values: Оруулах утгуудын жагсаалт
    
    Returns:
        Эрэмбэлсэн дараалал
    """
    sorted_queue = deque()
    
    for value in values:
        # Хоосон бол шууд нэмэх
        if len(sorted_queue) == 0:
            sorted_queue.append(value)
        # Хамгийн ихээс их бол эцэст нь нэмэх
        elif value >= sorted_queue[-1]:
            sorted_queue.append(value)
        # Хамгийн багаас бага бол эхэнд нэмэх
        elif value <= sorted_queue[0]:
            sorted_queue.appendleft(value)
        # Дундаас олох
        else:
            # Зөв байрыг олох (энгийн хувилбар)
            temp = deque()
            inserted = False
            
            while sorted_queue:
                current = sorted_queue.popleft()
                if not inserted and value <= current:
                    temp.append(value)
                    inserted = True
                temp.append(current)
            
            sorted_queue = temp
    
    return sorted_queue


# ============================================================================
# ДАСГАЛ 3: Хоёр жагсаалтаас гурав дахь жагсаалт үүсгэх
# ============================================================================

def create_third_list(listOne, listTwo):
    """
    Эхний жагсаалтаас сондгой индекс элемент, 
    хоёр дахь жагсаалтын тэгш индекс элементийг сонгон 
    гуравдахь жагсаалтыг гаргах
    
    Args:
        listOne: Эхний жагсаалт
        listTwo: Хоёр дахь жагсаалт
    
    Returns:
        Гуравдахь жагсаалт
    """
    result = []
    
    # Эхний жагсаалтаас сондгой индекс (1, 3, 5, ...)
    for i in range(len(listOne)):
        if i % 2 == 1:  # Сондгой индекс
            result.append(listOne[i])
    
    # Хоёр дахь жагсаалтаас тэгш индекс (0, 2, 4, ...)
    for i in range(len(listTwo)):
        if i % 2 == 0:  # Тэгш индекс
            result.append(listTwo[i])
    
    return result


# ============================================================================
# ТУРШИХ ПРОГРАМ
# ============================================================================

def main():
    print("=" * 70)
    print("ДАСГАЛ 1: STACK КЛАСС")
    print("=" * 70)
    
    stack = Stack()
    stack.push('T1')
    stack.push('T2')
    stack.push('T3')
    print('stack:', stack)
    print('stack.is_empty():', stack.is_empty())
    print('stack.length():', stack.length())
    print('stack.top():', stack.top())
    print('stack.pop():', stack.pop())
    print('stack:', stack)
    
    print("\n" + "=" * 70)
    print("ДАСГАЛ 2: ЭРЭМБЭЛСЭН ДАРААЛАЛ")
    print("=" * 70)
    
    # Туршилт 1: Санамсаргүй дараалалтай утгууд
    values1 = [5, 2, 8, 1, 9, 3]
    result1 = insert_sorted(values1)
    print(f"Оролт: {values1}")
    print(f"Эрэмбэлсэн дараалал: {list(result1)}")
    
    # Туршилт 2: Өөр жишээ
    values2 = [15, 3, 10, 7, 1, 20]
    result2 = insert_sorted(values2)
    print(f"\nОролт: {values2}")
    print(f"Эрэмбэлсэн дараалал: {list(result2)}")
    
    print("\n" + "=" * 70)
    print("ДАСГАЛ 3: ГУРАВ ДАХЬ ЖАГСААЛТ ҮҮСГЭХ")
    print("=" * 70)
    
    listOne = [3, 6, 9, 12, 15, 18, 21]
    listTwo = [4, 8, 12, 16, 20, 24, 28]
    listThree = create_third_list(listOne, listTwo)
    
    print(f"listOne = {listOne}")
    print(f"listTwo = {listTwo}")
    print(f"\nlistOne-ийн сондгой индекс элементүүд: {[listOne[i] for i in range(len(listOne)) if i % 2 == 1]}")
    print(f"listTwo-ийн тэгш индекс элементүүд: {[listTwo[i] for i in range(len(listTwo)) if i % 2 == 0]}")
    print(f"\nlistThree = {listThree}")
    print("=" * 70)


if __name__ == "__main__":
    main()
