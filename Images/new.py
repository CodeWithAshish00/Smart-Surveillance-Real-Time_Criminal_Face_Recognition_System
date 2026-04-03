

import mysql.connector as mc

connection = mc.connect(host="localhost",
                        user='root',
                        password="Admin7017@")


curr = connection.cursor()
curr.execute()




# import mysql.connector

# conn = mysql.connector.connect(
#     host="localhost", user='root', password="Admin7017@")

# # print(conn.connection_id)

# curr = conn.cursor()

# curr.execute("CREATE DATABASE db1")


# conn.close()
