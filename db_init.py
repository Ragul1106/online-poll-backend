from models import Base, engine, SessionLocal, Poll, Option

Base.metadata.create_all(engine)

session = SessionLocal()
if session.query(Poll).count() == 0:
    poll = Poll(question="What is your favorite programming language?")
poll.options = [
Option(text="Python"),
Option(text="JavaScript"),
Option(text="Java"),
Option(text="C#"),
]
session.add(poll)
session.commit()


session.close()
print("Database initialized with sample poll.")