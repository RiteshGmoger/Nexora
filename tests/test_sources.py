import httpx
from sqlalchemy.orm import Session

from app.db.engine import make_engine, migrate
from app.db.models import Opportunity
from app.services import chat, link_checks, sources


def test_worldwide_and_separate_application_links(tmp_path):
    engine = make_engine(f"sqlite:///{tmp_path / 'jobs.sqlite3'}")
    migrate(engine)
    lever = {"id":"test", "text":"Python Engineer", "country":"US", "categories":{"location":"Honolulu", "commitment":"Internship"},
             "descriptionPlain":"Use Python.", "hostedUrl":"https://jobs.lever.co/example/test",
             "applyUrl":"https://jobs.lever.co/example/test/apply", "workplaceType":"remote"}
    ashby = {"title":"Research Intern", "location":"Paris, France", "employmentType":"Internship", "descriptionPlain":"Study research findings.",
             "jobUrl":"https://jobs.ashbyhq.com/example/posting", "applyUrl":"https://jobs.ashbyhq.com/example/posting/application",
             "isListed":True, "publishedAt":"2026-12-01T05:00:00Z"}
    with Session(engine) as db:
        result = sources.refresh(db,[("lever","example","Example"),("ashby","example","Example")],
                                 fetch=lambda url: [lever] if "lever.co" in url else [ashby,{**ashby,"isListed":False}])
        assert [row["count"] for row in result] == [1,1]
        usa = chat.catalogue(db,{"location":"USA"},{}).matches
        europe = chat.catalogue(db,{"location":"Europe"},{}).matches
        world = chat.catalogue(db,{"location":"worldwide"},{}).matches
        assert usa[0][0].apply_url.endswith("/apply") and usa[0][0].country == "US"
        assert usa[0][0].url != usa[0][0].apply_url
        assert usa[0][0].first_seen
        assert europe[0][0].published and len(world) == 2

        job = db.query(Opportunity).filter_by(external_id="test").one()
        sources.refresh(db,[("lever","example","Example")],fetch=lambda url: [{**lever,"id":"alias"}])
        assert job.external_id == "test" and job.status == "active"


def test_link_validation_respects_unknown_and_redirect_boundaries():
    def handler(request):
        if request.url.host == "boards.greenhouse.io":
            return httpx.Response(302, headers={"Location":str(request.url).replace("boards.greenhouse.io","job-boards.greenhouse.io")})
        if request.url.path.endswith("/1"):
            return httpx.Response(200, content=b'<button>Apply for this job</button>')
        if request.url.path.endswith("/2"):
            return httpx.Response(403)
        return httpx.Response(302, headers={"Location":"https://example.test/"})

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        assert link_checks.check("https://boards.greenhouse.io/company/jobs/1",client) == ("confirmed",200)
        assert link_checks.check("https://boards.greenhouse.io/company/jobs/2",client) == ("unknown",403)
        assert link_checks.check("https://boards.greenhouse.io/company/jobs/3",client) == ("unknown",302)
