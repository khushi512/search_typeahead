"""
Generate 120 000+ synthetic search queries with Zipf-distributed counts.
Strategy: large subject × modifier cross-products + year/location variants.
Output: data/queries.csv  (columns: query, count)

Run from the project root:
    python scripts/generate_dataset.py
"""

import csv
import os
import random
from itertools import product as iprod

random.seed(42)
OUTPUT = os.path.join(os.path.dirname(__file__), "..", "data", "queries.csv")

# ────────────────────────────────────────────────────────────────────────────
# Helper
# ────────────────────────────────────────────────────────────────────────────

def cross(a, b):
    return [f"{x} {y}" for x, y in iprod(a, b)]

def cross3(a, b, c):
    return [f"{x} {y} {z}" for x, y, z in iprod(a, b, c)]

# ────────────────────────────────────────────────────────────────────────────
# Word banks
# ────────────────────────────────────────────────────────────────────────────

PROG_LANGS = [
    "python","javascript","typescript","java","c++","c#","go","rust","swift",
    "kotlin","php","ruby","scala","r","dart","perl","lua","haskell","elixir",
    "clojure","f#","ocaml","julia","fortran","cobol","assembly","bash","powershell",
    "sql","plsql","html","css","scss","less","xml","yaml","json","graphql","solidity",
]

FRAMEWORKS = [
    "react","vue","angular","svelte","nextjs","nuxtjs","astro","remix","qwik",
    "nodejs","express","fastapi","django","flask","spring boot","laravel","rails",
    "asp.net","phoenix","gin","fiber","actix","rocket",
    "tensorflow","pytorch","keras","scikit-learn","xgboost","lightgbm","huggingface",
    "flutter","react native","ionic","xamarin","maui",
    "electron","tauri","qt","gtk","wxwidgets",
]

TECH_TOOLS = [
    "docker","kubernetes","helm","terraform","ansible","puppet","chef","vagrant",
    "git","github","gitlab","bitbucket","jira","confluence","trello","notion",
    "nginx","apache","caddy","traefik","haproxy",
    "redis","memcached","elasticsearch","opensearch","kafka","rabbitmq","nats","celery",
    "aws","azure","google cloud","ibm cloud","oracle cloud","digitalocean","heroku","vercel",
    "vscode","vim","neovim","emacs","intellij","pycharm","webstorm","sublime text",
    "postman","insomnia","swagger","graphiql","curl",
    "prometheus","grafana","kibana","datadog","new relic","sentry",
    "sonarqube","jenkins","github actions","circleci","travis ci","teamcity",
    "webpack","vite","esbuild","rollup","parcel","babel",
    "linux","ubuntu","debian","fedora","arch linux","centos","alpine","macos",
]

DATABASES = [
    "mysql","postgresql","sqlite","oracle database","sql server","mariadb","db2",
    "mongodb","couchdb","dynamodb","cosmos db","firestore","realm",
    "redis","memcached","cassandra","hbase","scylladb",
    "neo4j","amazonneptune","arangodb",
    "influxdb","timescaledb","questdb",
    "snowflake","bigquery","redshift","databricks","clickhouse",
    "supabase","planetscale","neon","turso","firebase",
]

DATA_AI_TOPICS = [
    "machine learning","deep learning","artificial intelligence","neural networks",
    "natural language processing","computer vision","speech recognition",
    "reinforcement learning","generative ai","large language models",
    "transformer architecture","attention mechanism","bert","gpt","llama","mistral",
    "stable diffusion","midjourney","dall-e","image generation","text to image",
    "chatgpt","openai api","anthropic claude","gemini ai","copilot",
    "data science","data engineering","data analysis","data visualization",
    "etl pipeline","data warehouse","data lake","feature engineering",
    "pandas","numpy","matplotlib","seaborn","plotly","bokeh",
    "apache spark","hadoop","airflow","dbt","great expectations",
    "recommendation systems","anomaly detection","time series forecasting",
    "supervised learning","unsupervised learning","clustering","classification",
]

CS_CONCEPTS = [
    "algorithms","data structures","dynamic programming","graph algorithms",
    "sorting algorithms","binary search","linked list","binary tree","heap",
    "hash table","queue","stack","trie","segment tree","fenwick tree",
    "system design","distributed systems","microservices","monolith","serverless",
    "rest api","grpc","websockets","http","tcp ip","dns","load balancing",
    "caching","cdn","rate limiting","circuit breaker","saga pattern",
    "design patterns","solid principles","clean code","refactoring",
    "unit testing","integration testing","tdd","bdd","mocking",
    "devops","ci cd","devsecops","site reliability engineering","chaos engineering",
    "blockchain","cryptocurrency","smart contracts","defi","nft",
    "cybersecurity","penetration testing","ethical hacking","owasp","jwt","oauth",
    "cloud computing","serverless","edge computing","fog computing","iot",
    "agile","scrum","kanban","sprint planning","standup meeting",
]

TECH_MODIFIERS = [
    "tutorial","tutorial for beginners","advanced tutorial","complete guide",
    "example","examples","cheat sheet","quick reference","documentation",
    "interview questions","interview prep","coding interview",
    "project ideas","project for beginners","portfolio project",
    "course","free course","online course","certification","bootcamp",
    "2024","2023","latest version","update 2024","tutorial 2024",
    "installation","install on windows","install on mac","install on linux",
    "download","setup guide","configuration","getting started",
    "best practices","performance tips","optimization","debugging",
    "vs code","vs code extension","plugin","extension",
    "error","common errors","fix error","not working","solution",
    "github repository","open source projects","github actions",
    "for data science","for web development","for automation","for beginners",
    "functions","classes","oop","decorators","generators","async",
    "string manipulation","file handling","regex","json parsing",
    "api integration","rest api","web scraping","automation script",
    "testing","unit tests","pytest","jest","mocha","cypress",
    "deployment","production","docker deployment","kubernetes deployment",
    "salary","jobs","career path","future scope","demand in 2024",
    "comparison","vs python","vs javascript","differences",
]

# ─── PHONES ──────────────────────────────────────────────────────────────────

IPHONE_MODELS = ["iphone 15","iphone 15 pro","iphone 15 pro max","iphone 15 plus",
                  "iphone 14","iphone 14 pro","iphone 14 pro max","iphone 13",
                  "iphone 13 pro","iphone 12","iphone se","iphone 11"]
SAMSUNG_MODELS = ["samsung galaxy s24","samsung galaxy s24 ultra","samsung galaxy s24 plus",
                   "samsung galaxy s23","samsung galaxy s23 ultra","samsung galaxy s22",
                   "samsung galaxy a54","samsung galaxy a34","samsung galaxy a14",
                   "samsung galaxy m34","samsung galaxy f54","samsung galaxy z fold5",
                   "samsung galaxy z flip5"]
PIXEL_MODELS = ["google pixel 8","google pixel 8 pro","google pixel 7","google pixel 7a",
                 "google pixel 6","google pixel fold"]
OTHER_PHONES = ["oneplus 12","oneplus 11","oneplus nord 3","xiaomi 14","xiaomi 13",
                 "redmi note 13 pro","redmi note 12","poco f5","poco x5 pro",
                 "vivo v29","vivo v27","oppo reno 11","oppo find x6",
                 "motorola edge 40","motorola razr","nothing phone 2","realme 12 pro"]
PHONE_ATTRS  = ["price","review","specifications","camera review","camera test",
                 "buy online","price in india","unboxing","vs iphone 15",
                 "battery life","fast charging","display review","gaming performance",
                 "best case","cover","screen protector","charger","accessories",
                 "india launch","release date","worth buying","pros and cons",
                 "comparison","price drop","flipkart","amazon"]

# ─── LAPTOPS ─────────────────────────────────────────────────────────────────

LAPTOPS = ["macbook pro m3","macbook air m2","macbook air m3","macbook pro 14",
            "macbook pro 16","macbook pro m2",
            "dell xps 15","dell xps 13","dell inspiron 15","dell latitude",
            "hp spectre x360","hp envy 15","hp pavilion","hp omen",
            "lenovo thinkpad x1 carbon","lenovo thinkpad e14","lenovo ideapad slim 5",
            "lenovo legion 5","lenovo yoga slim",
            "asus zenbook 14","asus rog zephyrus","asus vivobook 15","asus tuf gaming",
            "surface pro 9","surface laptop 5","surface laptop studio",
            "acer predator helios","acer swift 3","acer nitro 5",
            "msi creator","msi raider","razer blade 15","lg gram 14","lg gram 16"]
LAPTOP_ATTRS = ["review","price","specifications","best for programming",
                 "gaming","for students","under 50000","under 1 lakh",
                 "battery life","display quality","keyboard","build quality",
                 "ram upgrade","ssd upgrade","india price","2024","buy"]

# ─── AUDIO ───────────────────────────────────────────────────────────────────

EARPHONES = ["airpods pro 2","airpods 3","airpods max","sony wh1000xm5","sony wh1000xm4",
              "bose quietcomfort 45","bose qc earbuds","samsung galaxy buds 2 pro",
              "jabra evolve2 85","sennheiser momentum 4","anker soundcore q45",
              "jbl live 660","nothing ear 2","oneplus buds pro 2",
              "boat rockerz 550","boat airdopes 141","noise buds vs104","realme buds air 5",
              "skullcandy crusher","marshall major 4","meze audio","focal clear"]
AUDIO_ATTRS = ["review","price","sound quality","noise cancellation","battery life",
                "vs sony xm5","vs airpods pro","india price","buy","worth it",
                "microphone quality","call quality","2024","unboxing"]

# ─── STREAMING ───────────────────────────────────────────────────────────────

STREAMING_SVCS = ["netflix","amazon prime","hotstar","disney plus","hbo max",
                   "apple tv plus","youtube premium","peacock","paramount plus",
                   "zee5","sonyliv","jiocinema","voot","mxplayer","ullu"]
STREAMING_ATTRS = ["subscription price","how to cancel","free trial","plans india",
                    "best shows","new releases 2024","download","4k content",
                    "family plan","student discount","how to watch on tv",
                    "vs netflix","student plan","yearly plan","monthly price"]

# ─── SHOWS & MOVIES ──────────────────────────────────────────────────────────

SHOWS = [
    "game of thrones","breaking bad","stranger things","money heist","squid game",
    "dark","ozark","succession","the crown","wednesday","you netflix",
    "emily in paris","bridgerton","the witcher","loki","house of the dragon",
    "rings of power","andor","mandalorian","better call saul","peaky blinders",
    "narcos","mindhunter","black mirror","altered carbon","the boys","invincible",
    "mirzapur","sacred games","panchayat","tvf pitchers","scam 1992",
    "family man","aspirants","kota factory","patal lok","four more shots",
    "bandish bandits","delhi crime","made in heaven","rocket boys","maharani",
    "aarya","breathe into the shadows","special ops","the family man season 3",
    "friends","the office","how i met your mother","big bang theory","sherlock",
    "modern family","parks and recreation","community","arrested development",
    "grey's anatomy","this is us","yellowstone","1883","the last of us",
    "euphoria","ted lasso","severance","white lotus","only murders in the building",
]
SHOW_ATTRS = ["all seasons","season 1","season 2","season 3","finale explained",
               "cast","review","watch online","download","episode list",
               "similar shows","imdb rating","trailer","release date","return season"]

BOLLYWOOD = ["jawan","pathaan","animal","dunki","fighter","adipurush","salaar",
              "leo","kalki 2898 ad","pushpa 2","kgf chapter 2","rrr",
              "brahmastra","gangubai kathiawadi","bhool bhulaiyaa 2","baahubali",
              "dangal","pk","3 idiots","dilwale dulhania le jayenge","sholay",
              "kabir singh","uri","article 15","andhadhun","drishyam 2"]
HOLLYWOOD = ["avengers endgame","spider-man no way home","batman 2022","avatar 2",
              "oppenheimer 2023","barbie 2023","dune part 2","top gun maverick",
              "guardians of the galaxy 3","fast x","john wick 4","mission impossible 7",
              "indiana jones 5","the marvels","aquaman 2","shazam 2",
              "deadpool 3","captain america 4","thunderbolts","blade 2024"]
MOVIE_ATTRS = ["full movie","trailer","cast","review","download","watch online",
                "box office collection","imdb rating","streaming on netflix",
                "behind the scenes","awards","budget","release date"]

# ─── MUSIC ───────────────────────────────────────────────────────────────────

INTL_ARTISTS = ["taylor swift","drake","ed sheeran","the weeknd","billie eilish",
                  "ariana grande","dua lipa","harry styles","post malone","kendrick lamar",
                  "bad bunny","olivia rodrigo","sza","travis scott","eminem",
                  "rihanna","beyonce","adele","coldplay","imagine dragons",
                  "bts","blackpink","stray kids","twice","newjeans","seventeen"]
INDIAN_ARTISTS = ["arijit singh","shreya ghoshal","ap dhillon","diljit dosanjh",
                   "neha kakkar","badshah","yo yo honey singh","nucleya","anirudh",
                   "sid sriram","a r rahman","shankar ehsaan loy","vishal shekhar",
                   "jubin nautiyal","darshan raval","armaan malik","atif aslam"]
MUSIC_ATTRS = ["new song 2024","songs list","best songs","top hits","album",
                "concert 2024","tour dates","spotify","apple music","youtube",
                "biography","net worth","live performance","collaboration",
                "latest album","award","grammy","blockbuster hits"]

# ─── SPORTS ──────────────────────────────────────────────────────────────────

CRICKETERS = ["virat kohli","rohit sharma","ms dhoni","sachin tendulkar",
               "shubman gill","suryakumar yadav","kl rahul","hardik pandya",
               "jasprit bumrah","ravindra jadeja","r ashwin","mohammed siraj",
               "joe root","ben stokes","pat cummins","steve smith","david warner",
               "kane williamson","babar azam","shaheen afridi","mohammad rizwan"]
FOOTBALLERS = ["messi","ronaldo","neymar","mbappe","haaland","kevin de bruyne",
                "vinicius jr","bellingham","salah","benzema","lewandowski",
                "modric","pedri","gavi","raphinha","jamal musiala","florian wirtz"]
SPORTS_PEOPLE_ATTRS = ["net worth","age","wife","girlfriend","salary","biography",
                         "records","stats","century","wickets","goals","trophies",
                         "injury update","instagram","height","weight","latest news",
                         "ipl team","ipl 2024","retirement","transfer news"]

SPORT_EVENTS = ["ipl 2024","ipl schedule 2024","ipl points table","ipl auction 2024",
                 "cricket world cup 2024","t20 world cup","india vs australia",
                 "india vs pakistan","india vs england","ashes series",
                 "premier league 2024","la liga 2024","bundesliga","serie a",
                 "champions league final","euro 2024","copa america 2024",
                 "fifa world cup 2026","nba finals 2024","nba draft",
                 "wimbledon 2024","us open 2024","french open 2024","australian open",
                 "formula 1 2024","f1 standings 2024","monaco gp","british gp",
                 "paris olympics 2024","olympic schedule","olympic medals",
                 "pro kabaddi 2024","indian super league","kabaddi world cup",
                 "icc rankings","world test championship","pakistan super league"]
EVENT_ATTRS = ["schedule","live score","results","points table","winner",
                "highlights","live streaming","tickets","final","semi final",
                "squads","players list","broadcast channel","where to watch"]

# ─── TRAVEL ──────────────────────────────────────────────────────────────────

INDIAN_DESTINATIONS = ["goa","kerala","rajasthan","ladakh","manali","shimla",
                         "mussoorie","ooty","kodaikanal","coorg","munnar","darjeeling",
                         "varanasi","amritsar","agra","jaisalmer","udaipur","jodhpur",
                         "rishikesh","haridwar","dehradun","nainital","kasol","spiti valley",
                         "andaman and nicobar","lakshadweep","meghalaya","sikkim","arunachal"]
INTL_DESTINATIONS = ["dubai","singapore","london","paris","new york","tokyo","bangkok",
                      "bali","maldives","rome","barcelona","amsterdam","switzerland",
                      "istanbul","toronto","sydney","new zealand","south africa",
                      "vietnam","cambodia","indonesia","sri lanka","nepal","bhutan",
                      "egypt","greece","croatia","portugal","scotland","ireland"]
TRAVEL_ATTRS = ["travel guide","best time to visit","places to visit","things to do",
                 "budget","how to reach","hotels","resorts","best hotels","homestay",
                 "visa requirements","flight cost","train route","road trip",
                 "solo travel","couple travel","family trip","honeymoon package",
                 "adventure activities","food guide","local cuisine",
                 "from delhi","from mumbai","from bangalore","from chennai",
                 "in december","in summer","in monsoon","in october",
                 "travel package","itinerary","7 days itinerary"]

# ─── FOOD ────────────────────────────────────────────────────────────────────

FOODS = ["biryani","butter chicken","dal makhani","paneer tikka","palak paneer",
          "chicken tikka masala","rajma","chole bhature","pav bhaji","aloo paratha",
          "dosa","idli sambar","medu vada","uttapam","pesarattu",
          "pizza","pasta","spaghetti","lasagna","risotto","bruschetta",
          "burger","hot dog","sandwich","wrap","quesadilla","tacos","nachos",
          "sushi","ramen","udon","tempura","pad thai","dim sum","fried rice",
          "chocolate cake","cheesecake","tiramisu","brownies","pancakes","waffles",
          "gulab jamun","kheer","gajar ka halwa","jalebi","rasgulla","sandesh",
          "mango lassi","cold coffee","matcha latte","chai latte","smoothie bowl"]
FOOD_ATTRS = ["recipe","easy recipe","restaurant style","how to make at home",
               "ingredients","calories","healthy version","vegan recipe",
               "without oven","in 30 minutes","in cooker","for beginners",
               "street food style","restaurant near me","best in mumbai","best in delhi",
               "chef recipe","by sanjeev kapoor","step by step"]

# ─── HEALTH & FITNESS ────────────────────────────────────────────────────────

HEALTH_CONDITIONS = ["diabetes type 2","hypertension","anxiety disorder","depression",
                      "thyroid disorder","hypothyroidism","hyperthyroidism","pcod","pcos",
                      "arthritis","rheumatoid arthritis","osteoporosis","migraine",
                      "obesity","fatty liver","kidney stones","gallstones",
                      "vitamin d deficiency","vitamin b12 deficiency","iron deficiency",
                      "anemia","asthma","copd","sleep apnea","insomnia",
                      "back pain","neck pain","knee pain","shoulder pain","sciatica",
                      "acne","psoriasis","eczema","rosacea","hair fall","dandruff"]
HEALTH_ATTRS = ["symptoms","treatment","diet","home remedies","causes","medicine",
                 "yoga exercises","ayurvedic treatment","prevention","natural cure",
                 "doctor specialist","foods to avoid","foods to eat","exercise",
                 "how to manage","latest research","lifestyle changes"]

FITNESS_GOALS = ["weight loss","fat loss","muscle gain","6 pack abs","lean body",
                  "bulk up","toned body","lose belly fat","reduce thigh fat",
                  "improve stamina","increase strength","flexibility","posture correction"]
FITNESS_MODIFIERS = ["workout plan","diet plan","meal plan","for beginners","at home",
                      "gym workout","without equipment","yoga","cardio","hiit",
                      "for women","for men","for teenagers","over 40","morning routine",
                      "results in 30 days","before after","tips","mistakes to avoid"]

# ─── FINANCE ─────────────────────────────────────────────────────────────────

FINANCE_TOPICS = ["stock market","share market","nifty 50","sensex","nse","bse",
                   "mutual funds","sip","index funds","etf","equity funds","debt funds",
                   "bitcoin","ethereum","solana","dogecoin","crypto","binance","coinbase",
                   "ipo 2024","upcoming ipo","ipo grey market premium","allotment",
                   "income tax","itr filing","income tax slab","tax saving","80c",
                   "home loan","personal loan","car loan","gold loan","education loan",
                   "zerodha","groww","upstox","angel one","5paisa","dhan","coin",
                   "term insurance","health insurance","car insurance","ulip",
                   "gold investment","sovereign gold bond","fd","ppf","nps","epf",
                   "real estate investment","reit","realty","property investment"]
FINANCE_ATTRS = ["for beginners","how to start","best in india","2024","calculator",
                  "returns","risk","pros and cons","how to invest","step by step",
                  "tax","charges","review","comparison","vs fixed deposit"]

# ─── EDUCATION ───────────────────────────────────────────────────────────────

EXAMS = ["upsc","ias","ips","irs","upsc prelims","upsc mains","upsc interview",
          "jee main","jee advanced","neet","neet pg","aiims","clat","cuet",
          "gate","gate cse","gate ece","gate mechanical","gate civil",
          "cat","mat","cmat","gmat","xat","snap","iift",
          "ielts","toefl","gre","sat","act","ap exams",
          "sbi po","ibps po","rbi grade b","ssc cgl","ssc chsl","railway ntpc",
          "nda","cds","afcat","capf","cisf","bsf"]
EXAM_ATTRS = ["syllabus","preparation","books","study plan","coaching","online classes",
               "previous year papers","mock test","cut off","eligibility","age limit",
               "how to crack","topper strategy","free resources","youtube channel",
               "result 2024","exam date 2024","registration","admit card","answer key"]

COURSES = ["data science","machine learning","web development","full stack",
            "python programming","javascript","react js","nodejs","sql","excel",
            "digital marketing","seo","social media marketing","content writing",
            "graphic design","ui ux design","adobe photoshop","figma","canva",
            "video editing","premiere pro","after effects","final cut pro",
            "stock trading","options trading","forex trading","crypto trading",
            "yoga teacher training","fitness trainer","nutrition","cooking",
            "photography","filmmaking","music production","guitar","piano","singing"]
COURSE_ATTRS = ["free","online","certificate","for beginners","best platforms",
                 "coursera","udemy","edx","youtube","google certificate",
                 "placement","salary after","job guarantee","duration","fees",
                 "2024","with projects","for job","career change"]

# ─── MISC & TRENDING ─────────────────────────────────────────────────────────

MISC = [
    # How-tos
    "how to make money online","how to start a business in india",
    "how to write a resume","how to crack a job interview",
    "how to invest in stock market","how to start sip",
    "how to lose weight fast","how to build muscle at home",
    "how to learn english","how to improve communication skills",
    "how to be productive","how to manage time","how to reduce stress",
    "how to sleep better","how to meditate for beginners",
    "how to cook biryani at home","how to make pizza dough",
    "how to fix wifi not connecting","how to speed up windows",
    "how to edit videos on phone","how to grow on instagram",
    "how to start youtube channel","how to monetize youtube",
    # What is
    "what is machine learning","what is blockchain","what is defi",
    "what is gst","what is inflation","what is recession",
    "what is nifty 50","what is sensex","what is ipo",
    "what is chatgpt","what is generative ai","what is llm",
    "what is cloud computing","what is devops","what is agile",
    # Best X lists
    "best movies 2024","best web series 2024","best anime 2024",
    "best smartphone 2024","best laptop 2024","best headphones 2024",
    "best mutual funds 2024","best stocks to buy 2024","best crypto 2024",
    "best restaurants in mumbai","best restaurants in delhi","best cafes bangalore",
    "best programming languages 2024","best frameworks 2024","best ai tools 2024",
    "best places to visit india 2024","best international destinations",
    # News/Current
    "india vs australia live","ipl 2024 live","election results 2024",
    "budget 2024 highlights","new tax regime 2024","petrol price today",
    "gold price today","dollar rate today","sensex today","nifty today",
    "weather today mumbai","weather today delhi","aqi today delhi",
    # Government
    "aadhar card download","aadhar update","pan card apply online",
    "passport apply online","driving licence renewal","voter id download",
    "ration card apply","e-shram card","pm kisan status","pf balance check",
    "income tax refund status","gst registration","udyam registration",
    # Apps
    "whatsapp web","instagram reels download","facebook marketplace",
    "google maps offline","google pay upi","phonepe merchant","paytm fastag",
    "zomato order","swiggy offer","ola cab booking","uber pool",
    "flipkart big billion sale","amazon great indian festival",
    "myntra end of reason sale","meesho supplier","nykaa beauty",
]

# ────────────────────────────────────────────────────────────────────────────
# Build the query corpus
# ────────────────────────────────────────────────────────────────────────────

pool = set()

pool.update(cross(PROG_LANGS, TECH_MODIFIERS))
pool.update(cross(FRAMEWORKS, TECH_MODIFIERS))
pool.update(cross(TECH_TOOLS, TECH_MODIFIERS))
pool.update(cross(DATABASES, TECH_MODIFIERS))
pool.update(cross(DATA_AI_TOPICS, TECH_MODIFIERS))
pool.update(cross(CS_CONCEPTS, TECH_MODIFIERS))

pool.update(cross(IPHONE_MODELS, PHONE_ATTRS))
pool.update(cross(SAMSUNG_MODELS, PHONE_ATTRS))
pool.update(cross(PIXEL_MODELS, PHONE_ATTRS))
pool.update(cross(OTHER_PHONES, PHONE_ATTRS))

pool.update(cross(LAPTOPS, LAPTOP_ATTRS))
pool.update(cross(EARPHONES, AUDIO_ATTRS))

pool.update(cross(STREAMING_SVCS, STREAMING_ATTRS))

pool.update(cross(SHOWS, SHOW_ATTRS))
pool.update(cross(BOLLYWOOD, MOVIE_ATTRS))
pool.update(cross(HOLLYWOOD, MOVIE_ATTRS))

pool.update(cross(INTL_ARTISTS, MUSIC_ATTRS))
pool.update(cross(INDIAN_ARTISTS, MUSIC_ATTRS))

pool.update(cross(CRICKETERS, SPORTS_PEOPLE_ATTRS))
pool.update(cross(FOOTBALLERS, SPORTS_PEOPLE_ATTRS[:12]))
pool.update(cross(SPORT_EVENTS, EVENT_ATTRS))

pool.update(cross(INDIAN_DESTINATIONS, TRAVEL_ATTRS))
pool.update(cross(INTL_DESTINATIONS, TRAVEL_ATTRS))

pool.update(cross(FOODS, FOOD_ATTRS))

pool.update(cross(HEALTH_CONDITIONS, HEALTH_ATTRS))
pool.update(cross(FITNESS_GOALS, FITNESS_MODIFIERS))

pool.update(cross(FINANCE_TOPICS, FINANCE_ATTRS))

pool.update(cross(EXAMS, EXAM_ATTRS))
pool.update(cross(COURSES, COURSE_ATTRS))

pool.update(MISC)

# Add bare terms
for lst in [PROG_LANGS, FRAMEWORKS, TECH_TOOLS, DATABASES, DATA_AI_TOPICS,
            IPHONE_MODELS, SAMSUNG_MODELS, LAPTOPS, EARPHONES, STREAMING_SVCS,
            SHOWS, BOLLYWOOD, HOLLYWOOD, INTL_ARTISTS, INDIAN_ARTISTS,
            CRICKETERS, FOOTBALLERS, SPORT_EVENTS,
            INDIAN_DESTINATIONS, INTL_DESTINATIONS,
            FOODS, HEALTH_CONDITIONS, FITNESS_GOALS, FINANCE_TOPICS, EXAMS, COURSES]:
    pool.update(lst)

# ── Record the high-quality 2-way queries ────────────────────────────────────
good_pool = set(pool)   # everything so far is category-matched = good quality

# ── Systematic variants of good queries (stay within good territory) ──────────
YEAR_TAGS = ["2024", "2023", "2022"]

for q in list(good_pool):
    # year suffix — skip if already has a year
    if not any(y in q for y in YEAR_TAGS):
        pool.add(f"{q} 2024")
        pool.add(f"{q} 2023")

for q in list(good_pool):
    if "free" not in q and "paid" not in q:
        pool.add(f"{q} free")
    if "online" not in q:
        pool.add(f"{q} online")

for q in list(good_pool):
    if "youtube" not in q:
        pool.add(f"{q} youtube")

# "best X" — only for short (≤3 word) queries to avoid absurd phrases
short = [q for q in good_pool if len(q.split()) <= 3]
for q in short:
    if not q.startswith("best "):
        pool.add(f"best {q}")

# "how to" + bare tech subject names
for s in PROG_LANGS + FRAMEWORKS + DATA_AI_TOPICS[:20]:
    for verb in ["learn", "install", "use", "master", "understand"]:
        pool.add(f"how to {verb} {s}")

# 3-way tech: lang × framework × action (high semantic quality)
for lang in PROG_LANGS[:20]:
    for fw in FRAMEWORKS[:15]:
        pool.add(f"{lang} {fw} tutorial")
        pool.add(f"{lang} {fw} example")
        pool.add(f"{lang} with {fw}")

# country-specific product searches
REGIONS = ["india", "usa", "uk", "canada", "australia"]
for phone in IPHONE_MODELS + SAMSUNG_MODELS[:5]:
    for region in REGIONS:
        pool.add(f"{phone} price in {region}")

for dest in INDIAN_DESTINATIONS + INTL_DESTINATIONS:
    for m in ["january","february","march","april","may","june",
               "july","august","september","october","november","december"]:
        pool.add(f"{dest} in {m}")

# ── Filter & prioritise ───────────────────────────────────────────────────────
# good_pool (category-matched 2-way) gets higher Zipf counts than the variant pool.

MAX_QUERIES = 120_000

def clean(s):
    return s.strip().lower()

good_queries = sorted(
    {clean(q) for q in good_pool if 3 <= len(clean(q)) <= 100}
)
random.shuffle(good_queries)

extra_queries = sorted(
    {clean(q) for q in pool - good_pool if 3 <= len(clean(q)) <= 100}
    - set(good_queries)
)
random.shuffle(extra_queries)

# Good queries fill the high-rank slots; extras fill the rest up to 120k
queries = good_queries + extra_queries
queries = queries[:MAX_QUERIES]

print(f"Total unique queries: {len(queries):,}  "
      f"(good={len(good_queries):,}, extra={len(extra_queries):,})")

# ── Zipf counts ───────────────────────────────────────────────────────────────

data = [(q, max(10, int(1_000_000 / (r ** 1.07))))
        for r, q in enumerate(queries, start=1)]
data.sort(key=lambda x: x[1], reverse=True)

# ── Write ─────────────────────────────────────────────────────────────────────

os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
with open(OUTPUT, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["query", "count"])
    w.writerows(data)

print(f"Written to: {OUTPUT}")
print(f"  Rows      : {len(data):,}")
print(f"  Max count : {data[0][1]:,}  ({data[0][0]})")
print(f"  Min count : {data[-1][1]:,}  ({data[-1][0]})")
