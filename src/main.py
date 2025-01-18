import kerykeion as ky; 
import datetime as dt; 
import objects

if __name__=="__main__":
        # Display today's transits
        date = dt.datetime.today()
        todays_chart = ky.AstrologicalSubject("Now", date.year, date.month, date.day, date.hour, date.minute, "Miami", "US")
        print("\nToday's date is", date.date())
        objects.display_chart(todays_chart, date)

        # Ask for user input to create profile
        input("\nEnter any key to see birthchart")
        name = input("Enter your name: ")
        year = int(input("Enter year of birth: "))
        month = int(input("Enter month of birth: "))
        day = int(input("Enter day of birth: "))
        hour = int(input("Enter hour of birth: "))
        minute = int(input("Enter minute of birth: "))
        city = input("Enter city of birth: ")
        country = input("Enter country of birth: ")

        # Create user
        birthdate = dt.datetime(year, month, day, hour, minute)
        birthchart = ky.AstrologicalSubject("user_bday", year, month, day, hour, minute, city, country)
        user = objects.User(name=name, birthdate=birthdate, birthchart=birthchart)
        
        # Display user birthchart
        print(f"\n{user.name}'s birthchart")
        objects.display_chart(birthchart, birthdate)