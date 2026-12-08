# Custom hash table implementation using lists only

class HashTable:
    def __init__(self, size=40):
        self.size = size
        self.table = [[] for _ in range(size)]

    def hash_function(self, package_id):
        return int(package_id) % self.size

    def insert(self, package_id, address, deadline, city, zip_code, weight, status, delivery_time=None):
        
        index = self.hash_function(package_id)

       
        package_data = [
            int(package_id),
            address,
            deadline,
            city,
            zip_code,
            weight,
            status,
            delivery_time
        ]

        
        self.table[index].append(package_data)

    def lookup(self, package_id):
        
        index = self.hash_function(package_id)

       
        for package in self.table[index]:
            if int(package[0]) == int(package_id):
                return package

        return None