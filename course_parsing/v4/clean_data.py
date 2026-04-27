import json
import re

SOURCE = "courses.json"

def fix_names(courses):
    for course_id in courses:
        course = courses[course_id]
        course["full_name"] = course["full_name"].replace("TJ", "").replace("HN", "").replace("AV", "").replace("DE", "").strip()
        course["short_name"] = course["short_name"].replace("TJ", "").replace("HN", "").replace("AV", "").replace("DE", "").strip()

def remove_labs(courses):
    labnames = ["Astronomy Res", "Biotech Research", "Chem Analysis Res", "Comp Systems Res", "Engineering Res", "Mobile WebAppRes", "NeuroScience Res", "Oceanography Res", "Optics Res"]

    labs = dict()
    for course_id in courses:
        name = courses[course_id]["short_name"]
        if name in labnames:
            labs[course_id] = courses[course_id]
    for course_id in labs:
        del courses[course_id]
    return labs


def reverse_courses(courses):
    course_to_id = dict()
    for course_id in courses:
        course = courses[course_id]
        course_to_id[course["full_name"].lower()] = course_id
        course_to_id[course["short_name"].lower()] = course_id
    return course_to_id


def resolve_prereqs(courses):
    course_to_id = reverse_courses(courses)
    for course_id in courses:
        course = courses[course_id]
        if "prereqs" not in course:
            if course["prereq_string"] == "":
                course["prereqs"] = []
                continue
            parsed = parse_req(course["prereq_string"], course_to_id, course["short_name"])
            if parsed:
                course["prereqs"] = parsed
            else:
                print("Could not parse: %s (%s)" %
                      (course["full_name"], course["prereq_string"]))

def resolve_coreqs(courses):
    course_to_id = reverse_courses(courses)
    for course_id in courses:
        course = courses[course_id]
        if "coreqs" not in course:
            if course["coreq_string"] == "":
                course["coreqs"] = []
                continue
            parsed = parse_req(course["coreq_string"], course_to_id, course["short_name"])
            if parsed:
                course["coreqs"] = parsed
            else:
                print("Could not parse: %s (%s)" %
                      (course["full_name"], course["coreq_string"]))

def parse_req(unfixed_req, name_to_id, course_name):
    # The formatting of prereqs is nonexistent so it's honestly easiest to go through 
    # the json and correct them by hand, then let the script figure out the ids
    req = unfixed_req.replace("TJ", "").replace("HN", "").replace("AV", "").replace("DE", "").lower()
    if req == "" or req == "none":
        return list()
    result = list()
    splitter = re.compile(r',? or |, ')
    for subsection in splitter.split(req):
        section = list()
        for requirement in subsection.split(" and "):
            if requirement.strip() in name_to_id:
                section.append(name_to_id[requirement.strip()])
            elif any(phrase in requirement for phrase in ["demonstrated", "proficiency", "permission", "audition", "equivalency", "recommendation"]):
                continue
            else:
                replacement = input("Substitute for \"%s\" in %s: " % (
                    requirement, course_name)).lower()
                if replacement in name_to_id:
                    section.append(name_to_id[replacement])
                    print("Replacement found:",
                            name_to_id[replacement])
                elif replacement == "ignore":
                    continue
                else:
                    return None
        result.append(section)
    return result

def find_approval(courses):
    for course_id in courses:
        course = courses[course_id]
        if "permission" in course["prereq_string"] or "recommendation" in course["prereq_string"]: 
            course["approval"] = True
            for prereq in course["prereqs"]:
                if prereq == []: del prereq

def find_skiptests(courses):
    for course_id in courses:
        course = courses[course_id]
        if any(phrase in course["prereq_string"] for phrase in ["demonstrated proficiency", "equivalency exam", "equivalency test"]):
            course["skiptest"] = True
            for prereq in course["prereqs"]:
                if prereq == []: del prereq

def fix_language_categories(courses):
    for course_id in courses:
        course = courses[course_id]
        if course["category"] in ["Arabic", "Chinese", "French", "German", "Spanish", "Latin", "Korean", "Russian"]:
            course["category"] = "World Languages"

def list_categories(courses):
    categories = set()
    for course_id in courses:
        categories.add(courses[course_id]["category"])
    return categories


def set_ap(courses):
    for course_id in courses:
        course = courses[course_id]
        if course["weight"] > 0.9:
            if "AP" in course["short_name"]:
                course["ap"] = "ap"
            else:
                course["ap"] = "post"
        else:
            course["ap"] = "pre"


def add_summer_and_online(courses):
    for course_id in courses:
        course = courses[course_id]
        course["summer"] = False
        course["online"] = False
        course["online_only"] = False


def set_empty_prereqs(courses):
    for course_id in courses:
        if "prereqs" not in courses[course_id] or all(len(x) == 0 for x in courses[course_id]["prereqs"]):
            courses[course_id]["prereqs"] = []


def lexographic(courses):
    seen = set()
    batch = list()
    for course_id in courses:
        if len(courses[course_id]["prereqs"]) == 0:
            batch.append(course_id)
            courses[course_id]["lexographic"] = 0
    i = 0
    while len(batch) > 0:
        i += 1
        seen.update(batch)
        batch = list()
        for course_id in courses:
            if course_id not in seen and all(all(x in seen for x in subreq) for subreq in courses[course_id]["prereqs"]):
                courses[course_id]["lexographic"] = i
                batch.append(course_id)


def validate_prereqs(courses):
    for course_id in courses:
        for prereq in courses[course_id]["prereqs"]:
            for pre_id in prereq:
                if pre_id not in courses:
                    print("Unknown prereq %s in %s" % (pre_id, course_id))
    print("Checked all prereqs.")


def mark_online(courses, source):
    name_to_id = reverse_courses(courses)
    with open(source, 'r') as file:
        for line in file.readlines():
            if line.strip().lower() in name_to_id:
                courses[name_to_id[line.strip().lower()]]['online'] = True
            else:
                print(line.strip())


def int_to_string(courses):
    for x in courses:
        course = courses[x]
        course['equivalent'] = str(course['equivalent'])
        course['id'] = str(course['id'])


if __name__ == "__main__":
    with open(SOURCE, 'r', encoding='utf-8') as file:
        courses = json.load(file)

    fix_names(courses)
    print("Resolving prereqs")
    resolve_prereqs(courses)
    print()
    print("Resolving coreqs")
    resolve_coreqs(courses)

    find_approval(courses)
    find_skiptests(courses)

    fix_language_categories(courses)
    print()
    print("Categories:")
    print(*list_categories(courses), sep="\n")

    set_ap(courses)
    add_summer_and_online(courses)
    set_empty_prereqs(courses)
    lexographic(courses)
    validate_prereqs(courses)
    int_to_string(courses)

    labs = remove_labs(courses)

    with open(SOURCE, 'w', encoding='utf-8') as file:
        file.write(json.dumps(courses, indent=4, sort_keys=True))
    with open("labs.json", "w", encoding='utf-8') as file:
        file.write(json.dumps(labs, indent=4, sort_keys=True))
