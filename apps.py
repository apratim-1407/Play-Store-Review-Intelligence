# Single source of truth for which apps we scrape.
# side: "seeker" or "recruiter" -- the two-sided cut, structural not inferred.

APPS = {
    "apna":          {"id": "com.apnatime",                                  "side": "seeker"},
    "naukri":        {"id": "naukriApp.appModules.login",                    "side": "seeker"},
    "workindia":     {"id": "in.workindia.nileshdungarwal.workindiaandroid", "side": "seeker"},
    "foundit":       {"id": "com.monsterindia.seeker.views",                 "side": "seeker"},
    "indeed":        {"id": "com.indeed.android.jobsearch",                  "side": "seeker"},
    "naukri_rec":    {"id": "com.naukri.recruiterapp",                       "side": "recruiter"},
    "workindia_rec": {"id": "in.workindia.hireindia",                        "side": "recruiter"},
}