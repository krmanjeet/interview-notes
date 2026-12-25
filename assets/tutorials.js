/* Video tutorials and problem levels. Every video id was taken from the channel's own playlists or
   search results on YouTube. Format of a video: [~][Name:]id[@startSeconds]
   ~ means the lesson teaches the same technique with another problem.                              */
(function () {
  'use strict';

  // LeetCode number | level | Love Babbar | Apna College | English (NeetCode unless another name is given)
  var DSA = [
    '1|E|oVa8DfUDKTw@3688|0Fxc_jKj2vo|KLlXCFG5TnA',
    '2|M|S6ArmZGnRaA||wgFPrzTjm7s',
    '3|M||T-Oj2Ajj9vA|wiGpQwVHdE0',
    '4|H|||q6IEA26hvXc',
    '5|M|||XYQecbcd6_c',
    '7|M|0fwrMYPcGQ0@510||HAgLH58IgJQ',
    '10|H|~OgovJ9CB0hI||HAA8mgxlov8',
    '11|M||EbkMABpP52U|UuiTKBwPgAo',
    '13|E|||3jdxYj3DD98',
    '14|E|VTr3Nh7BadI||0sWShKIJoo4',
    '15|M|oVa8DfUDKTw@4287|K-RsltkN63w|jzZsG8n2R9A',
    '17|M|j1B33d0HGm4||0snEunUacZY',
    '19|M|~WN7Otgiz73s||XVuQxVej6y8',
    '20|E|BmZnJehDzyU@1020|NlHupEeDXzY|WTzjTskDFMg',
    '21|E|ogmBt6f9hw8|f8RPIb-0DDE|XIdigk956u0',
    '22|M|||s9fokUqJ76A',
    '25|H|_qmmR-F8Y4A|-swgIiMIlJo|1UOPsfP85V4',
    '26|E|||DEJAZBq0FDA',
    '28|E|||Gjkhm1gYIMw',
    '32|H|fZHxsCWnVFA||Cracking FAANG:D5b_JWlkXxw',
    '33|M|FygrNNhVXq4|6WNZQBHWQJs|U8XENwh8Oy8',
    '34|M|vIWRqAmDJdc||4sQL7R5ySUU',
    '35|E|~vIWRqAmDJdc||K-RYzDZkzCI',
    '36|M|~cpc875-ZBtk|~70cP3qtJp-s|TjFXEUCMqI8',
    '39|M|0erjAUWGOVo|jkgZw2WEaqA|GBKI9VSKdGg',
    '40|M|0erjAUWGOVo|~jkgZw2WEaqA|rSA3t6BDDwg',
    '41|H|||8g78yfzMlao',
    '42|H||UHHp8USwx4M|ZI2z5pq0TqA',
    '43|M|||1vZswirL8Y8',
    '45|M|~97G8rpG6CQg||dJ7sWiOoK7g',
    '46|M|Gt0fu5k8r2c|N4gJDGdhpLw|s7AvT7cGdSo',
    '48|M|iTr-6bF2y0Y||fMSJSS7eO1w',
    '49|M|||vzdNOK2oB2E',
    '50|M||WBzZCm46mFo|g9YQyYi4IQQ',
    '51|H|kZjxszWt8L0|BdSJnIdR-4s|Ph95IHmRp5M',
    '53|M|1EK1D1b9mB8|9IZYqostl2M|5WZl3MMT0Eg',
    '54|M|iTr-6bF2y0Y|XMpdvwUObho|BJnMZNwUk1M',
    '55|M|97G8rpG6CQg||Yan0cv2cLy8',
    '56|M|||44H3cEC2fFM',
    '57|M|||A8NUOmlwOlM',
    '62|M|||IlEsdxuD4lY',
    '66|E|||jIaA8boiG1s',
    '67|E|||keuWJ47xG8g',
    '69|E|6z2HK4o8qcU@1721||zdMhGxRWutQ',
    '70|E|3EcFfRqsQnQ|3GzA0mz6wp0|Y0lT9Fck7qI',
    '72|M|8HEjwf28LyE||XYi2-LPrwm4',
    '73|M|||T41rL0L3Pnw',
    '74|M|d4xNruN2h28|LEFFjgt5i6w|Ber2pi2C0j0',
    '75|M|~oVa8DfUDKTw@4493|J48aGjfjYTI|4xbWSRZHqac',
    '76|H|||jSto0O4AJbM',
    '78|M|_5HVq-TrK1g|pNzljlzDCiI|REOH22Xwdkk',
    '79|M|~wjqSZy4pMT4|~D8Yze9CDDAw|pfiQ_PS1g8E',
    '84|H|UArs625kacw|ysy1o-QEj3k|zx5Sw9130L0',
    '88|E|MPvr-LmaZmA@768|-1cLK6PaLsQ|P1Ic85RarKY',
    '90|M|_5HVq-TrK1g|pNzljlzDCiI|Vn2v6ajA7U0',
    '91|M|||6aEyTjOwlJU',
    '97|M|||3Rw3p9LrgvE',
    '98|M|pDURIj98e0I|dSBcCynP1nA|s6ATEkipzow',
    '100|E|nHMQ33LZ6oA@2640|tumW7jsjv68|vRbbcKXCxOw',
    '102|M|~5NiXlPrLslg|~eKJrXBCRuNQ|6ZnyEApgFYg',
    '104|E|nHMQ33LZ6oA|7tzHzN_Ehus|hTM3phVI6YQ',
    '105|M|ffE1xj51EBQ|33b1M980cCA|ihj4IQGZ2zc',
    '110|E|nHMQ33LZ6oA@1904|bh4eb_6SwRA|QfJsau0ItOY',
    '112|E|~QG0hE0R_ng4@1260|~AWJD__CfM6A|LSKQyOz_P8I',
    '121|E|BSRTUtvJSIk|WBzZCm46mFo|1pkOgXD63yU',
    '124|H||NIJN63astRc|Hr5cWUld4vU',
    '125|E|Wdjr6uoZ0e0@2566|dSRFgEs3a6A|jJXJ16kPFWg',
    '127|H|||h9iTnkgv05E',
    '128|M|||P6RZZMu_maU',
    '130|M|||9z2BunfoZ5Y',
    '131|M||aZ0B1eWkSVU|3jvWodd7ht0',
    '133|M|||mQeF6bN8hMk',
    '134|M||SmTow5Ht4iU|lJwbPZGo05A',
    '136|E|oVa8DfUDKTw@1003||qMPX1AOa83k',
    '138|M|lvjiAp2HhyU|8ze7Zopdsaw|5Y2EiZST97Y',
    '139|M|||Sx9NNgInc3A',
    '141|E|k7ZG0_-ZEI0|-1E8ZMS0gSs|gBTe7lFR3vc',
    '143|M|||S5bfdUTrKLM',
    '146|M||GsY6y0iPaHw|7ABFKPK2hD4',
    '150|M|||iu0082c4HDE',
    '152|M|~1EK1D1b9mB8|~9IZYqostl2M|lXVy6YWFcRM',
    '153|M|~6z2HK4o8qcU@93|~6WNZQBHWQJs|nIVW4P8b1VA',
    '155|M|OpwYmEBcPh0|wHDm-N2m2XY|qkLl7nAwDPo',
    '167|M|~oVa8DfUDKTw@3688|~_xqIp2rj8bo|cQ1Oz4ckceM',
    '169|E||_xqIp2rj8bo|7pnhv842keE',
    '172|M|||Code Scribbler:HIWJrPgk3yY',
    '190|E|||UcoN6UjAI64',
    '191|E|~MBv6HPXKUjU|~r-u4uh3QvsQ|5Km3utixwZs',
    '198|M|GnX6acHco0A|BRmLlJA6ncI|73r3KWiEvyk',
    '199|M|s1d8UGDCCN8|jeJTgKPydAw|d4zLyf32e3I',
    '200|M||AME6baBpswY|pV2kpPD66nE',
    '202|E|||ljz85bxOYJ0',
    '206|E|RPPgszbdYqQ|R-CKBYnOv1U|G0_I-ZF0S38',
    '207|M|~X2_tYUuthH8|37cJ38HadM4|EgI5nU9etnU',
    '208|M|Y6dOuGjwsxU|m9zawMC6QAI|oobqoCJlHA0',
    '210|M|~6XmzL04mlgQ|rZsgWxodGmM|Akt3glAwyfY',
    '211|M|~Y6dOuGjwsxU|~m9zawMC6QAI|BTf05gs_8iU',
    '212|H|~Y6dOuGjwsxU|~m9zawMC6QAI|asbcE9mZz_U',
    '213|M|Fe2GeXEzWM0|hSMJj9AdNBo|rWAJCfYYOvM',
    '215|M|~_9F2VgZcvdw||XEmy13g1Qxc',
    '217|E|~oVa8DfUDKTw@1846|~0Fxc_jKj2vo|3OamzN90kPg',
    '224|H|||Cracking FAANG:zsJ-J08Qgdk',
    '226|E|||OnSn2XEQ4MY',
    '230|M|pDURIj98e0I|Kq4BbvIhj44|5LUXSvjmGCw',
    '232|E|UQ-0QznEQSs|sFvP5Ois0CE|eanwa3ht3YQ',
    '234|E|fAd9WD6w7zU||yOzXms1J6Nk',
    '235|M|pDURIj98e0I|ORxkZ12FrU4|gs2LMfuOR9k',
    '236|M|QG0hE0R_ng4@630|oX5D0uKOMck|Greg Hogg:qhJMox7HV5Y',
    '238|M||TW2m8m_FNJE|bNvIQI2wAjk',
    '239|H|O-rHM2MdFIc|XwG5cozqfaM|DfljaUwZsOk',
    '242|E|||9UtInBqnCgA',
    '252|E|~HZOUwKCKF5o@418||PaJxqZVPhbg',
    '253|M|~HZOUwKCKF5o@418||FdzJmTCVyJU',
    '261|M|~1cSzxlhxOw8|~OZClCpPQDR4|bXsUuownnoQ',
    '268|E|~GS-7B21Ouh8|~0Fxc_jKj2vo|WnPLSRLSANE',
    '271|M|||B1k_sxOSgv8',
    '283|E|MPvr-LmaZmA@1609||aayNRwUN3Do',
    '286|M||~RmXo5SWkhCs|e69C6xhiSQE',
    '287|M|~oVa8DfUDKTw@1846|0Fxc_jKj2vo|wjYnzkAhcNk',
    '295|H|RrxpTWqj97A|NIUgvZxt3Lg|itmhHWaHupI',
    '297|H|||u4JAi2JJhI8',
    '300|M|MYHajVcnXSA|okgM58Tv9jQ|cjWnW0hdF1Y',
    '309|M|~dlKGCNVel6A||I7j0F7AHpb8',
    '312|H|||VFskby7lUbw',
    '322|M|YfsWiDHc5RI|~GBBRjI_1LRI|H9bfqozjoqs',
    '323|M|~KxLtIrCyXwE|~J1yCPIP-K8s|8f1XPm4WOUc',
    '329|H|||wCc_nd-GiEc',
    '338|E|~MBv6HPXKUjU|~r-u4uh3QvsQ|RyBM56RIWrM',
    '344|E|Wdjr6uoZ0e0@1114|~MOSjYaVymcU|_d0T_2Lk2qA',
    '347|M|~7mUKGHznpfg@1905|bZ5Sif6L7Jg|YPTqKIgVk-k',
    '355|M|||pNichitDD2E',
    '371|M|||gVUrDV4tZfY',
    '383|E|||Nikhil Lohia:5tkofg3RXOg',
    '387|E|~daRAMVFckYg|sqyCBvEQN9c|rBENYgWy3xU',
    '409|E|||_g9jrLuAphs',
    '416|M|KZ0_89LiVcM|~tEW-zDckvFw|IsvocB5BJhw',
    '417|M|||s-VkcjHqkGI',
    '424|M|||gqXU1UyA8pk',
    '435|M|~HZOUwKCKF5o@418||nONCGxWoUfM',
    '494|M|||g0npyaQtAQM',
    '518|M|TTC7ACw__Mk|~GBBRjI_1LRI|Mjy4hd2xgrs',
    '543|E|nHMQ33LZ6oA@854|aPyDPImR5UM|bkxqA8Rfv04',
    '560|M||KDH4mhFVvHw|fFVZt-6sgyo',
    '567|M|Wdjr6uoZ0e0@5010|VXewy91P0S4|UbyhOgBN834',
    '572|E||tumW7jsjv68|E36O5SWp-LE',
    '621|M|||s8p8ukTyA2I',
    '647|M|||4RACzI5-du8',
    '678|M|~XsMcdWj385Y||QhPdNS143Qg',
    '684|M|~KxLtIrCyXwE|~nnrjWxWMo3E|FXWRE67PLL0',
    '695|M||~AME6baBpswY|iJGr1OtmH0c',
    '703|E|||hOjcdrqMoQ8',
    '704|E|LfeH5aFeP7E|TbbSJrY5GqQ|s4DPM8ct1pI',
    '718|M|~y1b8pObvndA|~Esx-TxF5PSo|take U forward:_wP9mWNPL5w',
    '733|E||JI_e2RzARbM|Techdose:RwozX--B_Xs',
    '739|M|~CjLeiqW0Hz8|~NKbExYwvjb0|cTBiBSnjO3c',
    '743|M|~dVUR3Rm6biE|~8gYBHjtjWBI|EaphyqKU4PQ',
    '746|E|S31W3kohFDk|KwItlcfF9vE|ktmzAZWkEZ0',
    '763|M|||B7m8UmZE-vw',
    '787|M|~ijpVpsmpJtQ|CLmykzpeCCs|5eIK3zUdYmE',
    '846|M|||amnrMCVd2YI',
    '853|M|||Pr6T-3yB9RM',
    '875|M|~llTL_-2DEXI|~JRAByolWqhw|U2SozAs9RzA',
    '876|E|1mDsJYnZhz0|nzaHG0dme4g|A2_ldqM4QcY',
    '973|M|||rI2EBUEMfTk',
    '981|M|||fu2cD_6E8Hw',
    '994|M||RmXo5SWkhCs|y704fEOx0s0',
    '1046|E|||B-QCq79-Vfw',
    '1143|M|y1b8pObvndA|Esx-TxF5PSo|Ua0GhsJSlWM',
    '1448|M|||7cp5imvDzl4',
    '1584|M|~rnYBi9N_vw4|mEx8JJQJUs8|f7JOBJIC-NA',
    '1899|M|||kShkQLQZ9K4',
    '2013|M|||bahebearrDc',
    // ideas rather than single problems
    'dp||PGsgv6nXhLw|uBA8DkCBdco|mBNrRy2_hVs',
    'bfsdfs||b5kij1Akf9I|scQITTLgFJo|utDu3Q7Flrw',
    'kahn||6XmzL04mlgQ|BnQpaTZg6Sc|~EgI5nU9etnU',
    'unionfind||KxLtIrCyXwE|nnrjWxWMo3E|8f1XPm4WOUc',
    'backtrack||Xkxf5Hy10_8|pNzljlzDCiI|REOH22Xwdkk',
    'mergek||eccAKrmffh8@2015||q5a5OiGbT6Q'
  ];

  // "Popular" is the Blind 75 list
  var POPULAR = ' 1 3 5 11 15 19 20 21 23 33 39 48 49 53 54 55 56 57 62 70 73 76 79 91 98 100 102 104 105 121 124 125 128 133 139 141 143 152 153 190 191 198 200 206 207 208 211 212 213 217 226 230 235 238 242 252 253 261 268 269 271 295 297 300 322 323 338 347 371 417 424 435 572 647 1143 ';

  // titles from the notes that carry no LeetCode number
  var TITLES = {
    'detecting a linked list cycle': 141, 'merging overlapping intervals': 56, 'longest common substring': 718,
    'trailing zeroes in a factorial': 172, 'combination sum using backtracking': 39, 'plus one': 66,
    'first unique character': 387, 'reverse a character array': 344, 'find the first substring': 28,
    'roman numeral to integer': 13, 'find the middle linked list node': 876, 'check a linked list palindrome': 234,
    'find maximum tree depth': 104, 'compare two binary trees': 100, 'find the lowest common ancestor in a search tree': 235,
    'find the kth smallest search tree value': 230, 'check whether a tree is balanced': 110, 'find a root to leaf path sum': 112,
    'search insert position': 35, 'integer square root': 69, 'overflow safe binary search square root': 69,
    'find the minimum meeting rooms': 253, 'find the kth largest array value': 215, 'find the top k frequent values': 347,
    'find first and last position of element binary search time o log n space o 1': 34,
    'how do you approach dynamic programming': 'dp', 'bfs versus dfs': 'bfsdfs',
    'what does kahn s algorithm tell you if it can t visit every node': 'kahn',
    'why is path compression combined with union by rank important for union find s time complexity': 'unionfind',
    'in backtracking why is undoing the choice removing the last element necessary': 'backtrack',
    'why use a heap instead of just concatenating and sorting for merge k sorted lists': 'mergek',
    'what s the key insight that gets longest increasing subsequence from o n 2 down to o n log n': 300
  };

  // AWS lessons by Stephane Maarek. First matching rules win, at most three lessons for one question.
  var AWS = [
    [/shared responsibility/i, 'Shared responsibility', 'HlEv_9-VSxM'],
    [/IAM|user versus role|shared responsibility and access/i, 'IAM users and policies', '7DLD443HTM4'],
    [/IAM|task role|access S3|AccessDenied/i, 'IAM roles', 'M92fQXvvIf0'],
    [/least privilege|identity policy|explicit deny|AccessDenied/i, 'IAM policies', 'WVsgOGdaQwM'],
    [/least privilege/i, 'IAM best practices', 'BmkVTOsUadE'],
    [/security group|traffic controls/i, 'Security groups', '9QGDssApT2w'],
    [/\bALB\b|\bNLB\b|load balancing/i, 'Load balancing', 'qpHLRc4Qt1E'],
    [/target tracking|auto scaling|elasticity/i, 'Auto Scaling groups', 'jvMoWjsP7Pk'],
    [/on.demand/i, 'EC2 purchasing options', 'wNDOErA8WTY'],
    [/EC2 stop|instance stops/i, 'EC2 shutdown behaviour', 'IvhscSZCxcg'],
    [/Amazon EC2|EC2 ECS and Lambda|^Compute$/i, 'EC2 basics', 'eo0sp1xzYCY'],
    [/\bEBS\b|^Storage$/, 'Amazon EBS', 'VJBtqORxNLU'],
    [/\bEFS\b|^Storage$/, 'Amazon EFS', '4jy2FILK5R8'],
    [/aurora|\bRDS\b|^Databases$|AWS database/i, 'Amazon Aurora', 'ZCt3ctVfGIk'],
    [/\bDNS\b|regional failure|Networking and Content/i, 'Route 53', '10JKpg-eqZU'],
    [/lambda|cold start|serverless/i, 'AWS Lambda', 'd6lrokAELO0'],
    [/kinesis|^Analytics$/i, 'Amazon Kinesis', '07iZOEl0knc'],
    [/cloudwatch|observability|monitoring/i, 'CloudWatch metrics', '_xPihEu6p5Q'],
    [/cloudwatch|observability|monitoring/i, 'CloudWatch logs', 'ZCHwJLqPLj8'],
    [/AWS Config|Audit and Security/i, 'AWS Config', 'eiB2cwpV_H8'],
    [/infrastructure as code/i, 'CloudFormation', 'lixG0I__Kw0'],
    [/CI.?CD|Developer Tools/i, 'What is CI/CD?', 'N9KbmHhesmE'],
    [/secrets manager/i, 'Parameter Store', '3FUpyzc_raI'],
    [/service models/i, 'Types of cloud computing', 'AB7282pigCQ'],
    [/region|availability zone|global infrastructure/i, 'AWS cloud introduction', 'BxHaLBRZWyc'],
    [/\bcosts?\b|\bbill\b|financial/i, 'Budgets', 'fvz0cphjHjg'],
    [/highly available|reference architecture|architecture answer/i, 'Solution architecture', 'LRfpgJMjcSg']
  ];

  // the "Video tutorials" page
  var GUIDES = [
    { id: 'chatgpt', name: 'ChatGPT', by: 'OpenAI', text: 'The official introduction, then how to ask better questions.', videos: [
      { tab: 'Get started', by: 'OpenAI', id: 'GphgJjaKKhw' }, { tab: 'Ask better questions', by: 'OpenAI', id: 'P-8sCH6syag' }] },
    { id: 'claude', name: 'Claude', by: 'Anthropic', text: 'The official introduction, then prompting and Claude Code.', videos: [
      { tab: 'Get started', by: 'Anthropic', id: '0vZ_UVLhSQQ' }, { tab: 'Prompting 101', by: 'Anthropic', id: 'ysPbXH0LpIE' }, { tab: 'Claude Code', by: 'Anthropic', id: '6eBSHbLKuN0' }] },
    { id: 'aws', name: 'AWS', by: 'Stephane Maarek', topic: 'aws', text: 'The basics in order: cloud, access, servers, networking and serverless.', videos: [
      { tab: 'Cloud', by: 'Stephane Maarek', id: 'BxHaLBRZWyc' }, { tab: 'IAM', by: 'Stephane Maarek', id: '7DLD443HTM4' }, { tab: 'EC2', by: 'Stephane Maarek', id: 'eo0sp1xzYCY' },
      { tab: 'Load balancing', by: 'Stephane Maarek', id: 'qpHLRc4Qt1E' }, { tab: 'Auto Scaling', by: 'Stephane Maarek', id: 'jvMoWjsP7Pk' }, { tab: 'Aurora', by: 'Stephane Maarek', id: 'ZCt3ctVfGIk' }, { tab: 'Lambda', by: 'Stephane Maarek', id: 'd6lrokAELO0' }] }
  ];

  // important interview videos: id | name | topics | text, then one "tab | teacher | video id" line each
  [
    ['kafka|Kafka|messaging|Start with the idea, then Spring Boot, then the interview questions.',
      'Crash course|TechWorld with Nana|B7CwU_tNYIE', 'With Spring Boot|Java Techie|c7LPlWvxZcQ', 'Interview questions|Java Techie|HGLtFOZLtNI', 'More questions|Code Decode|Q7tU0B1bnSE',
      'Kafka vs RabbitMQ|Hello Interview|1HOVtQ-_fcE', 'Kafka Streams|Java Techie|ZJldB9GQTak', 'In Hindi|M Prashant|QI5WRCdp0vs'],
    ['sysdesign|System design|system-design|A framework first, then the building blocks, then full designs.',
      'Step-by-step guide|ByteByteGo|i7twT3x5yv8', 'How to prepare|Hello Interview|Ru54dxzCyD0', 'Beginner course|freeCodeCamp|m8Icp_Cid5o', 'API design|Hello Interview|DQ57zYedMdQ', 'Caching|Hello Interview|1NngTUYPdpI',
      'Consistent hashing|Gaurav Sen|zaRkONvyGr8', 'CAP theorem|Hello Interview|VdrEq0cODu4', 'Rate limiter|Hello Interview|MIJFyUPG4Z4', 'Design YouTube|Hello Interview|IUrQ5_g3XKs', 'Design Instagram|Gaurav Sen|QmX2NPkJTKg'],
    ['java|Core Java|core-java|The language from the start, then questions for experienced developers.',
      'Beginner course|Programming with Mosh|eIrMbAQSU34', 'Full course|Bro Code|xTtL8E4LzTQ', 'OOP|Engineering Digest|LqPl23MTK5o', 'Interview questions|Intellipaat|4Ib9amXl4gI', 'Tricky questions|GenZ Career|aTX1RTojkTE'],
    ['collections|Java collections|collections|The framework, and the HashMap question almost everybody gets.',
      'Full course|Anuj Kumar Sharma|rzA7UJ-hQn4', 'HashMap inside|Java Techie|1CJbB6SzjVw', 'HashMap in depth|Engineering Digest|tNRLAEuKn1w'],
    ['streams|Java 8 and streams|java8|Lambdas and streams, then the coding questions asked in interviews.',
      'Streams tutorial|Amigoscode|Q93JsQ8vcwY', 'Functional programming|Amigoscode|VRpHdSFWGPs', 'Stream questions|Java Techie|1Ps5F1PU72M', 'Cheat sheet|Java Techie|-RHvF37el-A', 'More questions|Code Decode|c7vfGswdUTU'],
    ['modernjava|Java 11, 17 and 21|modern-java|What changed after Java 8, and why it matters.',
      'Java 11|Ashok IT|4EBA7xyw4rI', 'Java 17 questions|Code Decode|HzzYTgkaWv4', 'Records|Coding with John|gJ9DYC-jswo', 'Sealed classes|Telusko|glvYULuaf-k', 'Java 10 to 21|Telusko|R5gbDv_3ylo', 'Virtual threads|Coding with John|gqs6IjSqYVA', 'Virtual threads in Spring|Java Techie|DZIC_Jrrg4U'],
    ['threads|Multithreading|concurrency|Threads, executors and CompletableFuture.',
      'Complete course|Riddhi Dutta|WldMTtUWqTg', 'ExecutorService|Defog Tech|6Oo-9Can3H8', 'CompletableFuture|Java Techie|GJ5Tx43q6KM', 'Long course|Java Brains|u2pMG4dkw-4'],
    ['jvm|JVM and garbage collection|jvm|Memory areas and how objects are cleaned up.',
      'Garbage collection|Coding with John|Mlbyft_MFYM', 'Memory in depth|Concept && Coding|vz6vSZRuS2M'],
    ['spring|Spring Boot|spring|Build an API, then the questions, then transactions.',
      'Beginner tutorial|Programming with Mosh|gJrjgg1KVL4', 'Full course|Telusko|-Fe0zk-F4OA', 'Interview questions 1|Java Techie|-_tPeb3VE6w', 'Interview questions 2|Java Techie|IdTdgTBXlFw', 'Transactions|Coder Army|E_Sb48BFoF0'],
    ['security|Spring Security, JWT and OAuth|security|How login works, and how to build it.',
      'Security and JWT|Telusko|oeni_9g7too', 'JWT with Spring Boot 3|Amigoscode|KxqlJblhzfI', 'What is JWT|Web Dev Simplified|7Q17ubqLfaM', 'What is OAuth|Java Brains|t4-416mg6iU', 'OAuth flows|Java Brains|3pZ3Nh8tgTE'],
    ['hibernate|Hibernate and JPA|hibernate|The basics, then the N+1 problem.',
      'For beginners|Telusko|qF20cAHKrXA', 'Crash course|Marco Codes|xHminZ9Dxm4', 'N+1 problem|Java Techie|zwF5ADW6eKs', 'N+1 questions|Code Decode|_6Ni_wxfoyI'],
    ['micro|Microservices|microservices|A full project, then the patterns interviewers ask about.',
      'With Spring Cloud|Java Techie|tljuDMmfJz8', 'Full project|Programming Techie|mPPhcU7oWDU', 'Top 25 questions|Java Brains|o36vWQCRrp0', 'Circuit breaker|Java Techie|b6R4dElDtRc', 'Saga pattern|ByteMonk|d2z78guUR4g', 'API gateway|Telusko|KeZhT5pLn4c'],
    ['rest|REST APIs|rest-api|What REST is, in a few minutes.',
      'What is REST|ByteByteGo|-mN3VyJuCjM', 'REST explained|IBM Technology|lsMQRaeKNDk', 'Crash course|Caleb Curry|qbLc5a9jdXo'],
    ['sql|SQL and databases|database|Learn SQL, then joins, window functions and transactions.',
      'Complete course|Apna College|hlGoQC332VM', 'Joins questions|techTFQ|xUsY2jWQa1w', 'Window functions|techTFQ|Ww71knvhQ-s', 'Interview questions|Intellipaat|oX5Y26O5dBE', 'ACID|ByteByteGo|GAe5oB742dw', 'Indexes|Hussein Nasser|Jemuod4wKWo', 'Redis|Web Dev Simplified|jgpVdJB2sKQ'],
    ['patterns|Design patterns and SOLID|design-patterns|Clean design, with Java examples.',
      'SOLID in Java|Java Techie|BM_lSZPMClo', 'Patterns in 18 minutes|Ashish Pratap Singh|rpt8PpIPhJQ', 'Creational patterns|Concept && Coding|OuNOyFg942M', 'Full course|The Curious Coder|VNyyC2IOvFo', 'Parking lot design|codeWithAryan|NU16qSPUmus'],
    ['devops|Docker, Kubernetes and CI/CD|devops|Containers first, then running them, then the pipeline.',
      'Docker|TechWorld with Nana|pg19Z8LL06w', 'Kubernetes|TechWorld with Nana|s_o8dwzRlu4', 'CI/CD|TechWorld with Nana|AknbizcLq4w', 'GitHub Actions|TechWorld with Nana|R8_veQiYBjI', 'Jenkins|TechWorld with Nana|7KCS70sCoK0'],
    ['git|Git|git|Everyday Git in about an hour.',
      'Beginner tutorial|Programming with Mosh|8JJ101D3knE', 'Git and GitHub|Apna College|Ez8F0nW6S-w', 'Git in 25 minutes|TechWorld with Nana|8944biinHgE'],
    ['frontend|JavaScript, TypeScript and React|frontend|The event loop, then React and its questions.',
      'Event loop|Akshay Saini|8zKuNo4ay8E', 'JavaScript questions|Intellipaat|MX48mv73jf8', 'TypeScript|Programming with Mosh|d56mG7DezGs', 'React course|Bro Code|CgkZ7MvWUAA', 'React questions|Akshay Saini|uE925hp9KDk', 'React questions, long|Interview Happy|IMEzmmP3WAs'],
    ['testing|Testing|testing|Unit tests in Spring Boot.',
      'JUnit 5 and Mockito|CodeSnippet by Chetan|XVFqOFKGeGM', 'Full guide|Ali Bouali|zK1O8pIx_oM', 'Mockito|Engineering Digest|YcAC59cvcV0'],
    ['payments|Payment systems|payments|A popular design question at fintech companies.',
      'Design a payment system|Code with Lucian|olfaBgJrUBI', 'Design Stripe|TechPrep|djc2vfpCvso'],
    ['behavioral|Behavioral interview|behavioral|Tell your story clearly.',
      'Tell me about yourself|Farah Sharghi|XNAIDss2Slc', 'STAR method|Self Made Millennial|ZSSID5mp93o', 'STAR questions|CareerVidz|uQEuo7woEEk'],
    ['patterns-dsa|Coding interview patterns|dsa|Patterns that cover most problems.',
      '15 patterns|Ashish Pratap Singh|DjYZk8nrXVY', '8 patterns|AlgoMonster|RYT08CaYq6A', 'Pattern course|freeCodeCamp|Z_c4byLrNBU']
  ].forEach(function (g) {
    var f = g[0].split('|');
    GUIDES.push({ id: f[0], name: f[1], topic: f[2], text: f[3], mixed: true, videos: g.slice(1).map(function (l) { var v = l.split('|'); return { tab: v[0], by: v[1], id: v[2] }; }) });
  });

  var byKey = {};
  DSA.forEach(function (line) { var f = line.split('|'); byKey[f[0]] = f; });

  function parse(s, tab, by) {
    if (!s) return { tab: tab, by: by, id: '' };
    var m = /^(~?)(?:([^:]+):)?([\w-]{11})(?:@(\d+))?$/.exec(s);
    return { tab: m[2] || tab, by: m[2] || by, id: m[3], start: +m[4] || 0, related: !!m[1] };
  }
  function keyOf(q) {
    var m = /^LC (\d+):/.exec(q.q);
    return m ? m[1] : TITLES[q.q.toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim()];
  }

  window.NotesTutorials = {
    guides: GUIDES,
    // adds level, popularity and videos to a question
    tag: function (q) {
      if (q.t === 'dsa') {
        var k = keyOf(q), f = byKey[k];
        if (!f) return;
        q.lvl = f[1];
        q.pop = POPULAR.indexOf(' ' + k + ' ') >= 0;
        q.vids = [parse(f[2], 'Love Babbar', 'Love Babbar'), parse(f[3], 'Apna College', 'Apna College'), parse(f[4], 'NeetCode', 'NeetCode')];
      } else if (q.t === 'aws') {
        var v = AWS.filter(function (r) { return r[0].test(q.q); }).slice(0, 3)
          .map(function (r) { return { tab: r[1], by: 'Stephane Maarek', id: r[2], start: 0 }; });
        if (v.length) q.vids = v;
      }
    }
  };
})();
