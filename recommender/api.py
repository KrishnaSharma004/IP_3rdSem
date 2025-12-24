#http request bhejega api ko data fetch krne ke liye using python.
import requests
import pandas as pd


class CodeforcesAPI:
    BASE_URL = 'https://codeforces.com/api'
    #fetching the data of all the problemset.
    def fetch_problems(self) -> pd.DataFrame:
        # using request python is sending a http request to the API, which will give us the data in JSON format.
        resp = requests.get(f"{self.BASE_URL}/problemset.problems")
        resp.raise_for_status()
        # data converted and stored in the JSON format.
        data = resp.json()['result']
        #JSON data is now converted in a DataFrame.
        probs = pd.DataFrame(data['problems'])
        stats = pd.DataFrame(data['problemStatistics'])
        df = probs.merge(stats[['contestId', 'index', 'solvedCount']],
                         on=['contestId', 'index'], how='left')
        ##problem_id bana rahe hai : contestId+index
        df['problem_id'] = df['contestId'].astype(str) + df['index']
        return df
    #fetching the user submissions data.
    def fetch_user_submissions(self, handle: str, max_count: int = 10000) -> pd.DataFrame:
        resp = requests.get(
            f"{self.BASE_URL}/user.status?handle={handle}&from=1&count={max_count}"
        )
        resp.raise_for_status()
        subs = pd.DataFrame(resp.json()['result'])
        #user ke jo accepted submission logs hai usko le rahe hai.
        subs = subs[subs.verdict == 'OK']
        subs['problem_id'] = subs.problem.apply(lambda p: f"{p['contestId']}{p['index']}")
        #eak problem ke many successfull submissions ho sakte hai n to duclicacy hata rahe hai.
        return subs[['problem_id']].drop_duplicates()
    #user ki rating fetch kr rahe hai.
    def fetch_user_rating(self, handle: str) -> int:
        resp = requests.get(f"{self.BASE_URL}/user.info?handles={handle}")
        resp.raise_for_status()
        info = resp.json()['result'][0]
        return info.get('rating', 1500)
