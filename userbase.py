
import discord
from datetime import datetime
import pytz
from bottoken import token
import csv

class User:
    def __init__(self, id, timezone='-1', birthday='-1'):
        self.id = int(id)

        if timezone != '-1':
            self.timezone=pytz.timezone(timezone)
        else:
            self.timezone = timezone

        if birthday != '-1':
            self.birthday=datetime.strptime(birthday, '%d/%m/%Y')
        else:
            self.birthday = birthday

    def get_id(self):
        return self.id

    def set_timezone(self, timezone):
        try:       #if valid timezone, add to database
            user_time_zone = pytz.timezone(timezone)
            self.timezone=user_time_zone
        
        except pytz.exceptions.UnknownTimeZoneError: # syntax error check 
            print("Error, incorrect timezone")

    def get_timezone(self):
        if self.timezone != '-1':
            return self.timezone
        else:
            # print("Error: no timezone")
            return -1

    def get_current_time(self):
        if self.get_timezone() != -1:
            return datetime.now(self.timezone).strftime('%X')
        else:
            return -1

    def get_birthday(self):
        if self.birthday != '-1':
            return self.birthday.strftime('%d/%m/%Y')
        else:
            # print("Error: birthday not found")
            return -1

    def get_birthday_fancy(self):
        if self.birthday != '-1':
            return self.birthday.strftime('%d %B')
        else:
            # print("Error: birthday not found")
            return -1

    def set_birthday(self, birthday):
        try:
            self.birthday=datetime.strptime(birthday, '%d/%m/%Y')
        except ValueError:
            print("Error: invalid bday format")
            return -1

    def __str__(self):
        return f"""ID:\t\t{self.id}
Timezone:\t{self.get_timezone()}
Birthday:\t{self.get_birthday()}
Next Birthday:\t{self.time_until_birthday()} days"""

    def time_until_birthday(self):
        if self.birthday == "-1":
            return -1
        
        now = datetime.now()

        # has birthday passed ?
        if (self.birthday.month, self.birthday.day) < (now.month, now.day):
            year = now.year + 1
        else:
            year = now.year

        next_birthday = datetime(
            year,
            self.birthday.month,
            self.birthday.day
        )

        return (next_birthday.date() - now.date()).days

class Userbase:
    users = []
    database_file = ""

    def __init__(self, file):
        self.database_file = file
        self.import_users()

    def import_users(self):
        with open(self.database_file, "r") as f:
            data=csv.reader(f)
            for row in data:
                new_user=User(id=row[0], timezone=row[1], birthday=row[2])
                self.users.append(new_user)

    def add_user(self, user):
        self.users.append(user)
        self.save_users()

    def get_user(self, id: int) -> User:
        for user in self.users:
            if user.get_id() == id:
                return user
        return -1

    def save_users(self):
        with open(self.database_file, "w", newline='') as f:
            writer = csv.writer(f, delimiter=",")
            for user in self.users:
                writer.writerow([user.get_id(), user.get_timezone(), user.get_birthday()])

    def get_all_user_ids(self):
        user_ids = []
        for user in self.users:
            user_ids.append(user.get_id())
        return user_ids

    def get_all_users(self):
        return self.users

    def get_all_timezones(self):
        timezones = []
        for user in self.users:
            if user.get_timezone() not in timezones and user.get_timezone() != -1:
                timezones.append(user.get_timezone())
        return timezones

    def get_users_by_timezone(self, timezone) -> list:
        tz_users = []
        for user in self.users:
            if user.get_timezone() == timezone:
                tz_users.append(user)
        return tz_users

if __name__ == "__main__":

    test_user = User(774648819009716254, 'Europe/Moscow', '12/04/2008')
    # print(test_user.get_current_time())
    # print(test_user.get_timezone())
    # print(test_user.get_birthday())
    # print(test_user)

    test_userbase = Userbase("database.csv")
    # print(test_userbase.users[1])

    # print(test_userbase.get_user(724900110177271869))
    print(test_userbase.users[1].get_current_time())
    # test_userbase.add_user(test_user)
    test_userbase.save_users()

    # for user in test_userbase.users:
    #     print(str(user) + "\n")

    # print(test_userbase.get_all_users())
    # for tz in test_userbase.get_all_timezones():
    #     print(tz)

    # print(test_userbase.get_users_by_timezone(pytz.utc)[0])

    print(test_userbase.users[0].time_until_birthday())

    users=test_userbase.get_all_users()
    usersNew = sorted(users, key=lambda x: x.time_until_birthday())
    for user in usersNew:
        print(f"{str(user)}\n")
