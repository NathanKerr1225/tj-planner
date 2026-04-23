import requests
import json


OUTPUT = "course_parsing/v4/courses.json"


def get_course_list():
    r = requests.get("https://apps.fcps.edu/CourseCatOnline/api/getPanelMenuData",
                     params={
                         "ssApp": "CourseCatOnline",
                         "LocationID": 503,
                         "GradeA": 0,
                         "GradeB": 0,
                         "GradeC": 0,
                         "pagename": "courselist"
                     },
                     headers={
                         "x-api-key":"0fa31fae-6748-4601-9d0e-67f36f0df941"
                     })
    try:
        groups = json.loads(r.text[7:])["tData"]["stCourseList"]["CourseGroups"]
    except:
        print(r.text[:16])
        exit()
    courses = dict()
    for group in groups:
        for category in group["CourseGroup"]:
            name = category['CourseGroupNavShort']
            print(f"Parsing category {name}: {len(category['Courses'])} courses found")
            for course in category['Courses']:
                if course['Catalog_Type_Code'] == 'Core': 
                    courses[course['Course_ID']] = parse_course(course, name)
    return courses
    


def parse_course(group_course_data, category):
    course = dict()
    course["short_name"] = group_course_data["CourseName"]
    course["full_name"] = group_course_data["ListCourseName"]
    course["category"] = category
    course["id"] = group_course_data["Course_ID"]
    course["num"] = group_course_data["CourseNum"]
    course["semester"] = not group_course_data["CourseDurationShort"] == "Year"
    if "weighted" not in group_course_data["CourseWeight"]:
        course["weight"] = 0
    elif "0.5" in group_course_data["CourseWeight"]:
        course["weight"] = 0.5
    else:
        course["weight"] = 1.0
    course["availability"] = [group_course_data["Grade" + str(x)] == "Y" for x in range(9, 13)]
    course["ap"] = group_course_data["COURSE_FLAG_AP"] == 1
    
    r = requests.get("https://apps.fcps.edu/CourseCatOnline/api/getCourseDetail",
                     params={
                         "ssApp": "CourseCatOnline",
                         "locationid": 503,
                         "courseid": course['id']
                     },
                     headers={
                         "x-api-key":"0fa31fae-6748-4601-9d0e-67f36f0df941"
                     })
    course_data = json.loads(r.text[7:])['tData'][0]
    course["prereq_string"] = course_data["Prerequisite"]
    course["coreq_string"] = course_data["Corequisite"]
    course["description"] = course_data["CourseDescription"]  # Tell me something I don't know...
    course["equivalent"] = course["id"]
    course["skippable"] = False
    return course


if __name__ == "__main__":
    #courses = dict()
    #course_list, categories = get_course_list()
    #print("Got %s ids" % (len(course_list)))
    #for i, entry in enumerate(course_list):
    #    print("Requesting {} ({:.2%})".format(entry[0], i/len(course_list)))
    #    course = get_course(*entry)
    #    courses[course["id"]] = course
    #with open(OUTPUT, 'w') as file:
    #    file.write(json.dumps(courses, indent=4))
    #print("Done!")
    #print("Categories found:", "\n".join(categories), sep="\n")
    open("courses.json","w").write(json.dumps(get_course_list()))
