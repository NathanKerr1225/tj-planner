import json

LAB_SOURCE = "labs.json"
COURSE_SOURCE = "courses.json"

def reverse_courses(courses):
    course_to_id = dict()
    for course_id in courses:
        course = courses[course_id]
        course_to_id[course["full_name"].lower()] = course_id
        course_to_id[course["short_name"].lower()] = course_id
    return course_to_id

def get_recommendations(lab):
    course_to_id = reverse_courses(courses)

    recs = list()
    inp = input(f"Enter recommended courses for {lab["full_name"]}:\n> ")
    while inp != "":
        rec = list()
        for course in inp.split(" and "):
            try:
                rec.append(course_to_id[course])
            except:
                continue
        recs.append(rec)
        inp = input("> ")
    lab["recommended"] = recs

if __name__ == "__main__":
    with open(LAB_SOURCE) as file:
        lab_courses = json.load(file)
    with open(COURSE_SOURCE) as file:
        courses = json.load(file)
    
    labs = dict()

    for lab_id in lab_courses:
        lab = lab_courses[lab_id]
        num = lab["num"]
        labs[num] = dict()
        labs[num]["full_name"] = lab["full_name"]
        labs[num]["short_name"] = lab["short_name"]
        labs[num]["description"] = lab["description"]
        labs[num]["prereqs"] = lab["prereqs"]
        labs[num]["prereq_string"] = lab["prereq_string"]
        labs[num]["num"] = num
        get_recommendations(labs[num])

    with open(LAB_SOURCE, "w") as file:
        file.write(json.dumps(labs, indent=4, sort_keys=True))