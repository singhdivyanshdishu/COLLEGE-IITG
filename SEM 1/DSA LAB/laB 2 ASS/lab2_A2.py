class Node:
    def __init__(self, data):
        self.data = data
        self.next = None


class SinglyLinkedList:
    def __init__(self):
        self.head = None

    # Create linked list
    def create(self):
        n = int(input("Enter number of nodes: "))

        for i in range(n):
            data = int(input(f"Enter value {i + 1}: "))
            self.insert_end(data)

        print("Linked list created successfully.")

    # Insert at beginning
    def insert_beginning(self, data):
        new_node = Node(data)
        new_node.next = self.head
        self.head = new_node

    # Insert at end
    def insert_end(self, data):
        new_node = Node(data)

        if self.head is None:
            self.head = new_node
            return

        current = self.head

        while current.next is not None:
            current = current.next

        current.next = new_node

    # Delete node by value
    def delete(self, value):
        if self.head is None:
            print("List is empty.")
            return

        # Delete first node
        if self.head.data == value:
            self.head = self.head.next
            print("Node deleted successfully.")
            return

        current = self.head

        while current.next is not None:
            if current.next.data == value:
                current.next = current.next.next
                print("Node deleted successfully.")
                return

            current = current.next

        print("Value not found.")

    # Search for a node
    def search(self, value):
        current = self.head
        position = 1

        while current is not None:
            if current.data == value:
                print(f"Node found at position {position}.")
                return

            current = current.next
            position += 1

        print("Node not found.")

    # Display all nodes
    def display(self):
        if self.head is None:
            print("List is empty.")
            return

        current = self.head

        print("Linked List:", end=" ")

        while current is not None:
            print(current.data, end="")

            if current.next is not None:
                print(" -> ", end="")

            current = current.next

        print(" -> None")


# Main menu
linked_list = SinglyLinkedList()

while True:
    print("\n===== SINGLY LINKED LIST =====")
    print("1. Create linked list")
    print("2. Insert at beginning")
    print("3. Insert at end")
    print("4. Delete by value")
    print("5. Search")
    print("6. Display")
    print("7. Exit")

    choice = int(input("Enter your choice: "))

    if choice == 1:
        linked_list.create()

    elif choice == 2:
        value = int(input("Enter value: "))
        linked_list.insert_beginning(value)

    elif choice == 3:
        value = int(input("Enter value: "))
        linked_list.insert_end(value)

    elif choice == 4:
        value = int(input("Enter value to delete: "))
        linked_list.delete(value)

    elif choice == 5:
        value = int(input("Enter value to search: "))
        linked_list.search(value)

    elif choice == 6:
        linked_list.display()

    elif choice == 7:
        print("Exiting program...")
        break

    else:
        print("Invalid choice.")
