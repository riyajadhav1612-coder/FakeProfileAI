from flask import Flask, render_template, request

app = Flask(__name__)

class FakeProfileAgent:

    def __init__(self):
        self.P_fake = 0.4
        self.P_real = 0.6

        self.P_lowFollowers_given_fake = 0.8
        self.P_lowFollowers_given_real = 0.2

        self.P_noDP_given_fake = 0.7
        self.P_noDP_given_real = 0.1

    def logical_rules(self, followers, following, account_age, has_dp):
        A = followers < 50
        B = following > 1000
        C = not has_dp
        D = account_age < 7

        return (A and B) or C or D

    def check_constraints(self, followers, following, bio_length, account_age):
        ratio = followers / (following + 1)

        if ratio < 0.2:
            return False
        if bio_length < 10:
            return False
        if account_age < 30:
            return False

        return True

    def naive_bayes(self, followers, has_dp):
        lowFollowers = followers < 50
        noDP = not has_dp

        prob_fake = self.P_fake
        if lowFollowers:
            prob_fake *= self.P_lowFollowers_given_fake
        if noDP:
            prob_fake *= self.P_noDP_given_fake

        prob_real = self.P_real
        if lowFollowers:
            prob_real *= self.P_lowFollowers_given_real
        if noDP:
            prob_real *= self.P_noDP_given_real

        if prob_fake > prob_real:
            return "FAKE PROFILE", round(prob_fake, 3)
        else:
            return "REAL PROFILE", round(prob_real, 3)

@app.route("/", methods=["GET", "POST"])
def home():
    result = None
    probability = None

    if request.method == "POST":
        followers = int(request.form["followers"])
        following = int(request.form["following"])
        bio_length = int(request.form["bio_length"])
        account_age = int(request.form["account_age"])
        has_dp = request.form["has_dp"] == "yes"

        agent = FakeProfileAgent()

        rule = agent.logical_rules(followers, following, account_age, has_dp)
        constraint = agent.check_constraints(followers, following, bio_length, account_age)
        nb_result, probability = agent.naive_bayes(followers, has_dp)

        if rule or not constraint or nb_result == "FAKE PROFILE":
            result = "FAKE PROFILE"
        else:
            result = "REAL PROFILE"

    return render_template("index.html", result=result, probability=probability)

if __name__ == "__main__":
    app.run(debug=True)