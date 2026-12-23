"""Easy and medium DSA problems that the notes did not have yet (written for the site).
Together with the problems from the notes they cover every easy and medium problem of the NeetCode 150 set.
ListNode, TreeNode and Node are the usual LeetCode classes."""

T = 'dsa'
ITEMS = []


def p(num, title, problem, idea, code, cost):
    ITEMS.append(dict(topic=T, q=f'LC {num}: {title}', md=f'''
**Problem.** {problem}

**Idea.** {idea}

```java
{code.strip()}
```

**Complexity.** {cost}
'''))


# --------------------------------------------------------------------- arrays and hashing
p(271, 'Encode and Decode Strings',
  'Turn a list of strings into one string and back. The strings may contain any character.',
  'A plain separator can also appear inside the data. Write the length first, then `#`, then the text, so the reader always knows how many characters to take.',
  '''
public String encode(List<String> strs) {
    StringBuilder sb = new StringBuilder();
    for (String s : strs) sb.append(s.length()).append('#').append(s);
    return sb.toString();
}

public List<String> decode(String s) {
    List<String> out = new ArrayList<>();
    int i = 0;
    while (i < s.length()) {
        int hash = s.indexOf('#', i);
        int len = Integer.parseInt(s.substring(i, hash));
        out.add(s.substring(hash + 1, hash + 1 + len));
        i = hash + 1 + len;
    }
    return out;
}
''', 'O(n) time and O(n) space, where n is the total number of characters.')

p(36, 'Valid Sudoku',
  'Check that a partly filled 9×9 board has no repeated digit in any row, column or 3×3 box.',
  'Keep one set of seen digits for each row, column and box. The box number is `(r / 3) * 3 + c / 3`.',
  '''
public boolean isValidSudoku(char[][] board) {
    boolean[][] row = new boolean[9][9], col = new boolean[9][9], box = new boolean[9][9];
    for (int r = 0; r < 9; r++) {
        for (int c = 0; c < 9; c++) {
            if (board[r][c] == '.') continue;
            int d = board[r][c] - '1', b = (r / 3) * 3 + c / 3;
            if (row[r][d] || col[c][d] || box[b][d]) return false;
            row[r][d] = col[c][d] = box[b][d] = true;
        }
    }
    return true;
}
''', 'O(1): the board always has 81 cells.')

# --------------------------------------------------------------------- two pointers and sliding window
p(167, 'Two Sum II - Input Array Is Sorted',
  'Find two numbers in a sorted array that add up to the target. Return their 1-based positions.',
  'Start with one pointer at each end. If the sum is too small move the left one, if it is too big move the right one. Sorting makes each move safe.',
  '''
public int[] twoSum(int[] a, int target) {
    int l = 0, r = a.length - 1;
    while (l < r) {
        int sum = a[l] + a[r];
        if (sum == target) return new int[]{l + 1, r + 1};
        if (sum < target) l++; else r--;
    }
    return new int[0];
}
''', 'O(n) time, O(1) space.')

p(424, 'Longest Repeating Character Replacement',
  'You may change at most k letters of a string. Find the longest substring that can be made of one repeated letter.',
  'Slide a window. It is valid while `window size - count of its most common letter <= k`. `max` never needs to go down, because only a larger value can improve the answer.',
  '''
public int characterReplacement(String s, int k) {
    int[] count = new int[26];
    int left = 0, max = 0, best = 0;
    for (int right = 0; right < s.length(); right++) {
        max = Math.max(max, ++count[s.charAt(right) - 'A']);
        while (right - left + 1 - max > k) count[s.charAt(left++) - 'A']--;
        best = Math.max(best, right - left + 1);
    }
    return best;
}
''', 'O(n) time, O(1) space.')

p(567, 'Permutation in String',
  'Does s2 contain any permutation of s1 as a substring?',
  'A permutation has the same letter counts. Slide a window of length `s1.length()` over s2 and compare the counts.',
  '''
public boolean checkInclusion(String s1, String s2) {
    if (s1.length() > s2.length()) return false;
    int[] need = new int[26], have = new int[26];
    for (char c : s1.toCharArray()) need[c - 'a']++;
    for (int i = 0; i < s2.length(); i++) {
        have[s2.charAt(i) - 'a']++;
        if (i >= s1.length()) have[s2.charAt(i - s1.length()) - 'a']--;
        if (Arrays.equals(need, have)) return true;
    }
    return false;
}
''', 'O(26 · n) time, O(1) space.')

# --------------------------------------------------------------------- stack
p(155, 'Min Stack',
  'Design a stack with push, pop, top and getMin, all in O(1).',
  'Next to every value store the minimum of the stack up to that point. Popping then restores the old minimum by itself.',
  '''
class MinStack {
    private final Deque<int[]> stack = new ArrayDeque<>();   // {value, minimum so far}

    public void push(int val) {
        int min = stack.isEmpty() ? val : Math.min(val, stack.peek()[1]);
        stack.push(new int[]{val, min});
    }
    public void pop()   { stack.pop(); }
    public int top()    { return stack.peek()[0]; }
    public int getMin() { return stack.peek()[1]; }
}
''', 'O(1) for every operation, O(n) space.')

p(150, 'Evaluate Reverse Polish Notation',
  'Evaluate an expression such as `["2","1","+","3","*"]`, which means (2 + 1) * 3.',
  'Push numbers. On an operator pop two values, apply it and push the result. The value popped first is the **right** operand, which matters for `-` and `/`.',
  '''
public int evalRPN(String[] tokens) {
    Deque<Integer> st = new ArrayDeque<>();
    for (String t : tokens) {
        switch (t) {
            case "+" -> st.push(st.pop() + st.pop());
            case "*" -> st.push(st.pop() * st.pop());
            case "-" -> { int b = st.pop(), a = st.pop(); st.push(a - b); }
            case "/" -> { int b = st.pop(), a = st.pop(); st.push(a / b); }
            default  -> st.push(Integer.parseInt(t));
        }
    }
    return st.pop();
}
''', 'O(n) time, O(n) space.')

p(22, 'Generate Parentheses',
  'List every valid combination of n pairs of parentheses.',
  'Build the string one bracket at a time. An opening bracket is allowed while fewer than n are used, a closing one only while it has an open partner. Invalid strings are never created.',
  '''
public List<String> generateParenthesis(int n) {
    List<String> out = new ArrayList<>();
    build(out, new StringBuilder(), 0, 0, n);
    return out;
}

private void build(List<String> out, StringBuilder sb, int open, int close, int n) {
    if (sb.length() == 2 * n) { out.add(sb.toString()); return; }
    if (open < n) {
        build(out, sb.append('('), open + 1, close, n);
        sb.setLength(sb.length() - 1);
    }
    if (close < open) {
        build(out, sb.append(')'), open, close + 1, n);
        sb.setLength(sb.length() - 1);
    }
}
''', 'O(4ⁿ / √n) results (the Catalan number), each of length 2n. O(n) recursion depth.')

p(853, 'Car Fleet',
  'Cars drive to a target on one lane and cannot overtake. How many fleets arrive?',
  'Sort by position and start with the car closest to the target. A car behind joins the fleet ahead if it would arrive at the same time or earlier. If it needs longer, it leads a new fleet.',
  '''
public int carFleet(int target, int[] position, int[] speed) {
    Integer[] order = new Integer[position.length];
    for (int i = 0; i < order.length; i++) order[i] = i;
    Arrays.sort(order, (a, b) -> position[b] - position[a]);   // closest to the target first
    int fleets = 0;
    double slowest = 0;
    for (int i : order) {
        double time = (double) (target - position[i]) / speed[i];
        if (time > slowest) { fleets++; slowest = time; }
    }
    return fleets;
}
''', 'O(n log n) time for sorting, O(n) space.')

# --------------------------------------------------------------------- binary search
p(74, 'Search a 2D Matrix',
  'Every row is sorted and starts after the end of the previous row. Find a target.',
  'Read as one long line the matrix is a sorted array. Index `m` maps to row `m / cols` and column `m % cols`, so one normal binary search is enough.',
  '''
public boolean searchMatrix(int[][] a, int target) {
    int cols = a[0].length, lo = 0, hi = a.length * cols - 1;
    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2, v = a[mid / cols][mid % cols];
        if (v == target) return true;
        if (v < target) lo = mid + 1; else hi = mid - 1;
    }
    return false;
}
''', 'O(log(m · n)) time, O(1) space.')

p(875, 'Koko Eating Bananas',
  'Find the smallest eating speed that finishes all piles within h hours. Each hour is spent on one pile only.',
  'This is binary search on the **answer**. If speed k is fast enough, every higher speed is too, so search for the first speed that works.',
  '''
public int minEatingSpeed(int[] piles, int h) {
    int lo = 1, hi = Arrays.stream(piles).max().getAsInt();
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        long hours = 0;
        for (int p : piles) hours += (p + mid - 1L) / mid;   // round up
        if (hours <= h) hi = mid; else lo = mid + 1;
    }
    return lo;
}
''', 'O(n log max) time, where max is the largest pile. O(1) space.')

p(153, 'Find Minimum in Rotated Sorted Array',
  'A sorted array of distinct numbers was rotated. Find the smallest one.',
  'Compare the middle with the right end. If the middle is bigger, the drop is to its right. Otherwise the minimum is the middle itself or to its left.',
  '''
public int findMin(int[] a) {
    int lo = 0, hi = a.length - 1;
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (a[mid] > a[hi]) lo = mid + 1; else hi = mid;
    }
    return a[lo];
}
''', 'O(log n) time, O(1) space.')

p(981, 'Time Based Key-Value Store',
  'Store values with a timestamp. `get(key, t)` returns the value set at the latest time that is not after t.',
  'Keep a `TreeMap` of timestamps for each key. `floorEntry(t)` is exactly the lookup that is asked for.',
  '''
class TimeMap {
    private final Map<String, TreeMap<Integer, String>> map = new HashMap<>();

    public void set(String key, String value, int timestamp) {
        map.computeIfAbsent(key, k -> new TreeMap<>()).put(timestamp, value);
    }
    public String get(String key, int timestamp) {
        TreeMap<Integer, String> times = map.get(key);
        if (times == null) return "";
        Map.Entry<Integer, String> e = times.floorEntry(timestamp);
        return e == null ? "" : e.getValue();
    }
}
''', 'O(log n) for set and get. Because timestamps only grow, a list with binary search also works and makes set O(1).')

# --------------------------------------------------------------------- linked list
p(143, 'Reorder List',
  'Change L0→L1→…→Ln into L0→Ln→L1→Ln-1→… without changing node values.',
  'Three known steps: find the middle with slow and fast pointers, reverse the second half, then merge the halves one node at a time.',
  '''
public void reorderList(ListNode head) {
    ListNode slow = head, fast = head;
    while (fast.next != null && fast.next.next != null) { slow = slow.next; fast = fast.next.next; }
    ListNode cur = slow.next, prev = null;
    slow.next = null;                       // cut the list in two
    while (cur != null) { ListNode nx = cur.next; cur.next = prev; prev = cur; cur = nx; }
    ListNode a = head, b = prev;
    while (b != null) {
        ListNode an = a.next, bn = b.next;
        a.next = b; b.next = an;
        a = an; b = bn;
    }
}
''', 'O(n) time, O(1) space.')

p(138, 'Copy List with Random Pointer',
  'Deep copy a linked list in which each node also has a `random` pointer to any node or null.',
  'First pass: create a copy of each node and remember old → new in a map. Second pass: connect `next` and `random` through the map.',
  '''
public Node copyRandomList(Node head) {
    Map<Node, Node> copy = new HashMap<>();
    for (Node n = head; n != null; n = n.next) copy.put(n, new Node(n.val));
    for (Node n = head; n != null; n = n.next) {
        copy.get(n).next = copy.get(n.next);        // get(null) returns null
        copy.get(n).random = copy.get(n.random);
    }
    return copy.get(head);
}
''', 'O(n) time, O(n) space. Placing each copy right after its original removes the map and gives O(1) extra space.')

p(287, 'Find the Duplicate Number',
  'An array holds n + 1 numbers from 1 to n, and one number is repeated. Find it without changing the array and with O(1) space.',
  'Read each value as a link to an index. Two positions with the same value point to the same index, so there is a cycle and its entrance is the duplicate. Use Floyd\'s algorithm.',
  '''
public int findDuplicate(int[] a) {
    int slow = a[0], fast = a[a[0]];
    while (slow != fast) { slow = a[slow]; fast = a[a[fast]]; }
    slow = 0;
    while (slow != fast) { slow = a[slow]; fast = a[fast]; }
    return slow;
}
''', 'O(n) time, O(1) space.')

p(146, 'LRU Cache',
  'Design a cache with a fixed capacity. When it is full, remove the least recently used key. get and put must be O(1).',
  'A hash map finds the node, and a doubly linked list keeps the order of use. A used node moves to the front and the node at the back is removed. In real code a `LinkedHashMap` with access order does the same, but interviewers normally want the list.',
  '''
class LRUCache {
    private static class Entry { int key, val; Entry prev, next; }

    private final int capacity;
    private final Map<Integer, Entry> map = new HashMap<>();
    private final Entry head = new Entry(), tail = new Entry();   // dummies, no null checks needed

    public LRUCache(int capacity) {
        this.capacity = capacity;
        head.next = tail; tail.prev = head;
    }
    public int get(int key) {
        Entry e = map.get(key);
        if (e == null) return -1;
        unlink(e); addFirst(e);
        return e.val;
    }
    public void put(int key, int value) {
        Entry e = map.get(key);
        if (e != null) unlink(e);
        else {
            if (map.size() == capacity) { map.remove(tail.prev.key); unlink(tail.prev); }
            e = new Entry(); e.key = key; map.put(key, e);
        }
        e.val = value;
        addFirst(e);
    }
    private void unlink(Entry e) { e.prev.next = e.next; e.next.prev = e.prev; }
    private void addFirst(Entry e) {
        e.next = head.next; e.prev = head;
        head.next.prev = e; head.next = e;
    }
}
''', 'O(1) for get and put, O(capacity) space.')

# --------------------------------------------------------------------- trees
p(572, 'Subtree of Another Tree',
  'Does the tree contain a subtree that is identical to `sub`?',
  'At every node ask "is it the same tree from here?" (LC 100). If not, try the left and right child.',
  '''
public boolean isSubtree(TreeNode root, TreeNode sub) {
    if (root == null) return sub == null;
    return same(root, sub) || isSubtree(root.left, sub) || isSubtree(root.right, sub);
}

private boolean same(TreeNode a, TreeNode b) {
    if (a == null || b == null) return a == b;
    return a.val == b.val && same(a.left, b.left) && same(a.right, b.right);
}
''', 'O(m · n) time in the worst case, O(height) space.')

p(1448, 'Count Good Nodes in Binary Tree',
  'A node is good if no node on the path from the root to it has a larger value. Count the good nodes.',
  'Carry the largest value of the path down the recursion.',
  '''
public int goodNodes(TreeNode root) { return count(root, Integer.MIN_VALUE); }

private int count(TreeNode n, int max) {
    if (n == null) return 0;
    int here = n.val >= max ? 1 : 0;
    max = Math.max(max, n.val);
    return here + count(n.left, max) + count(n.right, max);
}
''', 'O(n) time, O(height) space.')

# --------------------------------------------------------------------- heap
p(703, 'Kth Largest Element in a Stream',
  'Numbers keep arriving. After each one return the kth largest so far.',
  'Keep a **min** heap with only the k largest numbers. Its top is the kth largest.',
  '''
class KthLargest {
    private final PriorityQueue<Integer> heap = new PriorityQueue<>();
    private final int k;

    public KthLargest(int k, int[] nums) {
        this.k = k;
        for (int n : nums) add(n);
    }
    public int add(int val) {
        heap.offer(val);
        if (heap.size() > k) heap.poll();
        return heap.peek();
    }
}
''', 'O(log k) for each number, O(k) space.')

p(1046, 'Last Stone Weight',
  'Smash the two heaviest stones again and again. The difference goes back. What is left at the end?',
  'A max heap always gives the two heaviest stones.',
  '''
public int lastStoneWeight(int[] stones) {
    PriorityQueue<Integer> heap = new PriorityQueue<>(Collections.reverseOrder());
    for (int s : stones) heap.offer(s);
    while (heap.size() > 1) {
        int diff = heap.poll() - heap.poll();
        if (diff > 0) heap.offer(diff);
    }
    return heap.isEmpty() ? 0 : heap.peek();
}
''', 'O(n log n) time, O(n) space.')

p(973, 'K Closest Points to Origin',
  'Return the k points that are closest to (0, 0).',
  'Keep a **max** heap of size k by distance and drop the farthest point when it grows. The square root is not needed for comparing.',
  '''
public int[][] kClosest(int[][] points, int k) {
    PriorityQueue<int[]> heap = new PriorityQueue<>((a, b) -> Integer.compare(dist(b), dist(a)));
    for (int[] p : points) {
        heap.offer(p);
        if (heap.size() > k) heap.poll();
    }
    return heap.toArray(new int[0][]);
}

private int dist(int[] p) { return p[0] * p[0] + p[1] * p[1]; }
''', 'O(n log k) time, O(k) space.')

p(621, 'Task Scheduler',
  'Equal tasks need n other slots between them. What is the smallest number of slots for all tasks?',
  'The most frequent task sets the frame: `(max - 1)` blocks of length `n + 1`, plus one slot for every task that shares that maximum. If there are many different tasks no idle slot is needed, so the answer is at least the number of tasks.',
  '''
public int leastInterval(char[] tasks, int n) {
    int[] count = new int[26];
    int max = 0, withMax = 0;
    for (char t : tasks) max = Math.max(max, ++count[t - 'A']);
    for (int c : count) if (c == max) withMax++;
    return Math.max(tasks.length, (max - 1) * (n + 1) + withMax);
}
''', 'O(n) time, O(1) space.')

p(355, 'Design Twitter',
  'Support postTweet, follow, unfollow and getNewsFeed (the 10 newest tweets of the user and everyone they follow).',
  'Each user has a list of tweets in time order. Building a feed means merging sorted lists: put the newest tweet of each followed user in a max heap, take the newest one, then add the next older tweet of that user.',
  '''
class Twitter {
    private int clock = 0;
    private final Map<Integer, List<int[]>> tweets = new HashMap<>();      // user -> {time, tweetId}
    private final Map<Integer, Set<Integer>> following = new HashMap<>();

    public void postTweet(int userId, int tweetId) {
        tweets.computeIfAbsent(userId, k -> new ArrayList<>()).add(new int[]{clock++, tweetId});
    }
    public List<Integer> getNewsFeed(int userId) {
        Set<Integer> users = new HashSet<>(following.getOrDefault(userId, Set.of()));
        users.add(userId);
        PriorityQueue<int[]> heap = new PriorityQueue<>((a, b) -> b[0] - a[0]);   // {time, tweetId, user, index}
        for (int u : users) push(heap, u, tweets.getOrDefault(u, List.of()).size() - 1);
        List<Integer> feed = new ArrayList<>();
        while (!heap.isEmpty() && feed.size() < 10) {
            int[] t = heap.poll();
            feed.add(t[1]);
            push(heap, t[2], t[3] - 1);
        }
        return feed;
    }
    private void push(PriorityQueue<int[]> heap, int user, int i) {
        if (i < 0) return;
        int[] t = tweets.get(user).get(i);
        heap.offer(new int[]{t[0], t[1], user, i});
    }
    public void follow(int a, int b)   { following.computeIfAbsent(a, k -> new HashSet<>()).add(b); }
    public void unfollow(int a, int b) { following.getOrDefault(a, new HashSet<>()).remove(b); }
}
''', 'getNewsFeed is O(f log f) for f followed users, the other operations are O(1).')

# --------------------------------------------------------------------- backtracking
p(90, 'Subsets II',
  'List all subsets of an array that may contain duplicates. The result must not repeat a subset.',
  'Sort first so equal numbers are neighbours. On one level of the recursion use each value only once: skip it if it equals the one before.',
  '''
public List<List<Integer>> subsetsWithDup(int[] nums) {
    Arrays.sort(nums);
    List<List<Integer>> out = new ArrayList<>();
    build(nums, 0, new ArrayList<>(), out);
    return out;
}

private void build(int[] a, int start, List<Integer> cur, List<List<Integer>> out) {
    out.add(new ArrayList<>(cur));
    for (int i = start; i < a.length; i++) {
        if (i > start && a[i] == a[i - 1]) continue;
        cur.add(a[i]);
        build(a, i + 1, cur, out);
        cur.remove(cur.size() - 1);
    }
}
''', 'O(n · 2ⁿ) time, O(n) recursion depth.')

p(40, 'Combination Sum II',
  'Find all unique combinations that add up to the target. Each number may be used once, and the input may have duplicates.',
  'Same skip rule as Subsets II, and `i + 1` in the call because a number cannot be reused. After sorting you can stop as soon as a number is larger than what remains.',
  '''
public List<List<Integer>> combinationSum2(int[] a, int target) {
    Arrays.sort(a);
    List<List<Integer>> out = new ArrayList<>();
    pick(a, 0, target, new ArrayList<>(), out);
    return out;
}

private void pick(int[] a, int start, int left, List<Integer> cur, List<List<Integer>> out) {
    if (left == 0) { out.add(new ArrayList<>(cur)); return; }
    for (int i = start; i < a.length && a[i] <= left; i++) {
        if (i > start && a[i] == a[i - 1]) continue;
        cur.add(a[i]);
        pick(a, i + 1, left - a[i], cur, out);
        cur.remove(cur.size() - 1);
    }
}
''', 'O(n · 2ⁿ) time in the worst case, O(n) recursion depth.')

p(131, 'Palindrome Partitioning',
  'Split a string in every possible way so that each part is a palindrome.',
  'From the current position try every end. If that piece is a palindrome take it, solve the rest, then undo the choice.',
  '''
public List<List<String>> partition(String s) {
    List<List<String>> out = new ArrayList<>();
    cut(s, 0, new ArrayList<>(), out);
    return out;
}

private void cut(String s, int start, List<String> cur, List<List<String>> out) {
    if (start == s.length()) { out.add(new ArrayList<>(cur)); return; }
    for (int end = start; end < s.length(); end++) {
        if (!palindrome(s, start, end)) continue;
        cur.add(s.substring(start, end + 1));
        cut(s, end + 1, cur, out);
        cur.remove(cur.size() - 1);
    }
}

private boolean palindrome(String s, int l, int r) {
    while (l < r) if (s.charAt(l++) != s.charAt(r--)) return false;
    return true;
}
''', 'O(n · 2ⁿ) time, O(n) recursion depth.')

p(17, 'Letter Combinations of a Phone Number',
  'List all words that a string of digits 2 to 9 can spell on a phone keypad.',
  'One level of recursion for each digit, one branch for each of its letters.',
  '''
private static final String[] KEYS = {"", "", "abc", "def", "ghi", "jkl", "mno", "pqrs", "tuv", "wxyz"};

public List<String> letterCombinations(String digits) {
    List<String> out = new ArrayList<>();
    if (!digits.isEmpty()) spell(digits, new StringBuilder(), out);
    return out;
}

private void spell(String digits, StringBuilder sb, List<String> out) {
    if (sb.length() == digits.length()) { out.add(sb.toString()); return; }
    for (char c : KEYS[digits.charAt(sb.length()) - '0'].toCharArray()) {
        spell(digits, sb.append(c), out);
        sb.setLength(sb.length() - 1);
    }
}
''', 'O(n · 4ⁿ) time, O(n) recursion depth.')

# --------------------------------------------------------------------- tries
p(208, 'Implement Trie (Prefix Tree)',
  'Build a tree of letters with insert, search and startsWith.',
  'Each node has 26 children and a flag for "a word ends here". `search` and `startsWith` walk the same path, only `search` also checks the flag.',
  '''
class Trie {
    private final Trie[] next = new Trie[26];
    private boolean word;

    public void insert(String s) {
        Trie n = this;
        for (char c : s.toCharArray()) {
            if (n.next[c - 'a'] == null) n.next[c - 'a'] = new Trie();
            n = n.next[c - 'a'];
        }
        n.word = true;
    }
    public boolean search(String s)     { Trie n = walk(s); return n != null && n.word; }
    public boolean startsWith(String s) { return walk(s) != null; }

    private Trie walk(String s) {
        Trie n = this;
        for (char c : s.toCharArray()) {
            n = n.next[c - 'a'];
            if (n == null) return null;
        }
        return n;
    }
}
''', 'O(length of the word) for each operation.')

p(211, 'Design Add and Search Words Data Structure',
  'Add words, then search with `.` standing for any letter.',
  'Use a trie. For a normal letter follow one child. For `.` try all children with recursion.',
  '''
class WordDictionary {
    private final WordDictionary[] next = new WordDictionary[26];
    private boolean word;

    public void addWord(String s) {
        WordDictionary n = this;
        for (char c : s.toCharArray()) {
            if (n.next[c - 'a'] == null) n.next[c - 'a'] = new WordDictionary();
            n = n.next[c - 'a'];
        }
        n.word = true;
    }
    public boolean search(String s) { return find(s, 0); }

    private boolean find(String s, int i) {
        if (i == s.length()) return word;
        char c = s.charAt(i);
        if (c != '.') return next[c - 'a'] != null && next[c - 'a'].find(s, i + 1);
        for (WordDictionary child : next) if (child != null && child.find(s, i + 1)) return true;
        return false;
    }
}
''', 'O(L) to add a word of length L. A search is O(L) without dots and up to O(26ᴸ) if every letter is a dot.')

# --------------------------------------------------------------------- graphs
p(695, 'Max Area of Island',
  'In a grid of 0 and 1, find the size of the largest connected group of 1s.',
  'Flood fill from each unvisited land cell. Set visited cells to 0 and return 1 plus the area of the four neighbours.',
  '''
public int maxAreaOfIsland(int[][] g) {
    int best = 0;
    for (int r = 0; r < g.length; r++)
        for (int c = 0; c < g[0].length; c++) best = Math.max(best, area(g, r, c));
    return best;
}

private int area(int[][] g, int r, int c) {
    if (r < 0 || c < 0 || r == g.length || c == g[0].length || g[r][c] == 0) return 0;
    g[r][c] = 0;
    return 1 + area(g, r + 1, c) + area(g, r - 1, c) + area(g, r, c + 1) + area(g, r, c - 1);
}
''', 'O(m · n) time and space.')

p(417, 'Pacific Atlantic Water Flow',
  'Water flows to neighbours of equal or lower height. Which cells can reach both the Pacific (top and left edge) and the Atlantic (bottom and right edge)?',
  'Go backwards. Start at each ocean and climb to cells that are equal or higher. The answer is every cell reached from both oceans.',
  '''
public List<List<Integer>> pacificAtlantic(int[][] h) {
    int m = h.length, n = h[0].length;
    boolean[][] pac = new boolean[m][n], atl = new boolean[m][n];
    for (int r = 0; r < m; r++) { climb(h, pac, r, 0, 0); climb(h, atl, r, n - 1, 0); }
    for (int c = 0; c < n; c++) { climb(h, pac, 0, c, 0); climb(h, atl, m - 1, c, 0); }
    List<List<Integer>> out = new ArrayList<>();
    for (int r = 0; r < m; r++)
        for (int c = 0; c < n; c++) if (pac[r][c] && atl[r][c]) out.add(List.of(r, c));
    return out;
}

private void climb(int[][] h, boolean[][] seen, int r, int c, int from) {
    if (r < 0 || c < 0 || r == h.length || c == h[0].length || seen[r][c] || h[r][c] < from) return;
    seen[r][c] = true;
    climb(h, seen, r + 1, c, h[r][c]); climb(h, seen, r - 1, c, h[r][c]);
    climb(h, seen, r, c + 1, h[r][c]); climb(h, seen, r, c - 1, h[r][c]);
}
''', 'O(m · n) time and space.')

p(130, 'Surrounded Regions',
  'Turn every group of `O` that is fully surrounded by `X` into `X`.',
  'Only groups that touch the border survive. Mark those first, then flip every other `O` and restore the marked ones.',
  '''
public void solve(char[][] b) {
    int m = b.length, n = b[0].length;
    for (int r = 0; r < m; r++) { keep(b, r, 0); keep(b, r, n - 1); }
    for (int c = 0; c < n; c++) { keep(b, 0, c); keep(b, m - 1, c); }
    for (char[] row : b)
        for (int c = 0; c < n; c++) row[c] = row[c] == '#' ? 'O' : 'X';
}

private void keep(char[][] b, int r, int c) {
    if (r < 0 || c < 0 || r == b.length || c == b[0].length || b[r][c] != 'O') return;
    b[r][c] = '#';
    keep(b, r + 1, c); keep(b, r - 1, c); keep(b, r, c + 1); keep(b, r, c - 1);
}
''', 'O(m · n) time and space.')

p(286, 'Walls and Gates',
  'Fill each empty room (2147483647) with the distance to its nearest gate (0). Walls are -1.',
  'Start one BFS from **all** gates together. The first time a room is reached is along its shortest path.',
  '''
public void wallsAndGates(int[][] rooms) {
    int m = rooms.length, n = rooms[0].length;
    Deque<int[]> q = new ArrayDeque<>();
    for (int r = 0; r < m; r++)
        for (int c = 0; c < n; c++) if (rooms[r][c] == 0) q.add(new int[]{r, c});
    int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
    while (!q.isEmpty()) {
        int[] cur = q.poll();
        for (int[] d : dirs) {
            int r = cur[0] + d[0], c = cur[1] + d[1];
            if (r < 0 || c < 0 || r == m || c == n || rooms[r][c] != Integer.MAX_VALUE) continue;
            rooms[r][c] = rooms[cur[0]][cur[1]] + 1;
            q.add(new int[]{r, c});
        }
    }
}
''', 'O(m · n) time and space.')

p(210, 'Course Schedule II',
  'Return an order in which all courses can be taken, or an empty array if the prerequisites form a cycle.',
  'Kahn\'s algorithm: take courses with no open prerequisite, then lower the count of the courses that depend on them. If some course never reaches zero, there is a cycle.',
  '''
public int[] findOrder(int n, int[][] prerequisites) {
    List<List<Integer>> next = new ArrayList<>();
    for (int i = 0; i < n; i++) next.add(new ArrayList<>());
    int[] open = new int[n], order = new int[n];
    for (int[] p : prerequisites) { next.get(p[1]).add(p[0]); open[p[0]]++; }
    int tail = 0;
    for (int i = 0; i < n; i++) if (open[i] == 0) order[tail++] = i;
    for (int head = 0; head < tail; head++)              // order also works as the queue
        for (int c : next.get(order[head])) if (--open[c] == 0) order[tail++] = c;
    return tail == n ? order : new int[0];
}
''', 'O(V + E) time and space.')

p(684, 'Redundant Connection',
  'A tree got one extra edge. Find the edge that can be removed, the last one in the input if there are several.',
  'Add the edges one by one with union-find. The first edge whose two ends are already connected closes the cycle.',
  '''
public int[] findRedundantConnection(int[][] edges) {
    int[] parent = new int[edges.length + 1];
    for (int i = 0; i < parent.length; i++) parent[i] = i;
    for (int[] e : edges) {
        int a = find(parent, e[0]), b = find(parent, e[1]);
        if (a == b) return e;
        parent[a] = b;
    }
    return new int[0];
}

private int find(int[] parent, int x) {
    while (parent[x] != x) { parent[x] = parent[parent[x]]; x = parent[x]; }   // path compression
    return x;
}
''', 'O(n log n) time at worst with path compression alone, close to O(n) in practice. O(n) space.')

p(323, 'Number of Connected Components in an Undirected Graph',
  'Given n nodes and a list of edges, count the connected groups.',
  'Start with n groups. Each edge that joins two different groups lowers the count by one.',
  '''
public int countComponents(int n, int[][] edges) {
    int[] parent = new int[n];
    for (int i = 0; i < n; i++) parent[i] = i;
    int groups = n;
    for (int[] e : edges) {
        int a = find(parent, e[0]), b = find(parent, e[1]);
        if (a != b) { parent[a] = b; groups--; }
    }
    return groups;
}

private int find(int[] parent, int x) {
    while (parent[x] != x) { parent[x] = parent[parent[x]]; x = parent[x]; }
    return x;
}
''', 'Close to O(n + e) time, O(n) space. DFS from each unvisited node works too.')

p(261, 'Graph Valid Tree',
  'Do n nodes and the given edges form a valid tree?',
  'A tree has exactly `n - 1` edges and no cycle. With the right number of edges, no cycle also means everything is connected.',
  '''
public boolean validTree(int n, int[][] edges) {
    if (edges.length != n - 1) return false;
    int[] parent = new int[n];
    for (int i = 0; i < n; i++) parent[i] = i;
    for (int[] e : edges) {
        int a = find(parent, e[0]), b = find(parent, e[1]);
        if (a == b) return false;          // this edge closes a cycle
        parent[a] = b;
    }
    return true;
}

private int find(int[] parent, int x) {
    while (parent[x] != x) { parent[x] = parent[parent[x]]; x = parent[x]; }
    return x;
}
''', 'Close to O(n) time, O(n) space.')

p(1584, 'Min Cost to Connect All Points',
  'Connect all points with the smallest total cost. The cost between two points is their Manhattan distance.',
  'This is a minimum spanning tree. Every pair of points has an edge, so the array version of Prim\'s algorithm fits: always add the point that is cheapest to reach from the tree.',
  '''
public int minCostConnectPoints(int[][] p) {
    int n = p.length, total = 0;
    int[] cost = new int[n];
    boolean[] in = new boolean[n];
    Arrays.fill(cost, Integer.MAX_VALUE);
    cost[0] = 0;
    for (int k = 0; k < n; k++) {
        int u = -1;
        for (int i = 0; i < n; i++) if (!in[i] && (u == -1 || cost[i] < cost[u])) u = i;
        in[u] = true;
        total += cost[u];
        for (int v = 0; v < n; v++)
            if (!in[v]) cost[v] = Math.min(cost[v], Math.abs(p[u][0] - p[v][0]) + Math.abs(p[u][1] - p[v][1]));
    }
    return total;
}
''', 'O(n²) time, O(n) space.')

p(743, 'Network Delay Time',
  'A signal starts at node k. How long until all nodes have it, or -1 if some never get it?',
  'Dijkstra\'s algorithm gives the shortest time to every node, and the answer is the largest of them.',
  '''
public int networkDelayTime(int[][] times, int n, int k) {
    Map<Integer, List<int[]>> graph = new HashMap<>();
    for (int[] t : times) graph.computeIfAbsent(t[0], x -> new ArrayList<>()).add(new int[]{t[1], t[2]});
    Map<Integer, Integer> done = new HashMap<>();
    PriorityQueue<int[]> heap = new PriorityQueue<>((a, b) -> a[1] - b[1]);   // {node, time}
    heap.offer(new int[]{k, 0});
    int last = 0;
    while (!heap.isEmpty()) {
        int[] cur = heap.poll();
        if (done.putIfAbsent(cur[0], cur[1]) != null) continue;
        last = cur[1];
        for (int[] e : graph.getOrDefault(cur[0], List.of()))
            if (!done.containsKey(e[0])) heap.offer(new int[]{e[0], cur[1] + e[1]});
    }
    return done.size() == n ? last : -1;
}
''', 'O(E log E) time, O(V + E) space.')

p(787, 'Cheapest Flights Within K Stops',
  'Find the cheapest price from src to dst with at most k stops.',
  'Bellman-Ford with a limit: k stops means at most k + 1 flights, so relax all flights k + 1 times. Copy the prices before each round so that one round adds only one flight.',
  '''
public int findCheapestPrice(int n, int[][] flights, int src, int dst, int k) {
    int[] cost = new int[n];
    Arrays.fill(cost, Integer.MAX_VALUE);
    cost[src] = 0;
    for (int round = 0; round <= k; round++) {
        int[] next = cost.clone();
        for (int[] f : flights)
            if (cost[f[0]] != Integer.MAX_VALUE) next[f[1]] = Math.min(next[f[1]], cost[f[0]] + f[2]);
        cost = next;
    }
    return cost[dst] == Integer.MAX_VALUE ? -1 : cost[dst];
}
''', 'O(k · flights) time, O(n) space.')

# --------------------------------------------------------------------- dynamic programming
p(746, 'Min Cost Climbing Stairs',
  'Each step has a cost and you climb one or two steps at a time. Reach the top as cheaply as possible, starting at step 0 or 1.',
  'The cost to reach step i is the cheaper of the two steps before it. Only the last two values are needed.',
  '''
public int minCostClimbingStairs(int[] cost) {
    int a = 0, b = 0;                       // cheapest way to stand on step i-2 and i-1
    for (int i = 2; i <= cost.length; i++) {
        int c = Math.min(a + cost[i - 2], b + cost[i - 1]);
        a = b; b = c;
    }
    return b;
}
''', 'O(n) time, O(1) space.')

p(213, 'House Robber II',
  'Like House Robber, but the houses stand in a circle, so the first and the last one are neighbours.',
  'You can never rob both the first and the last house. Solve the straight version twice, once without the last house and once without the first, and take the better result.',
  '''
public int rob(int[] a) {
    if (a.length == 1) return a[0];
    return Math.max(line(a, 0, a.length - 2), line(a, 1, a.length - 1));
}

private int line(int[] a, int from, int to) {
    int prev = 0, best = 0;
    for (int i = from; i <= to; i++) {
        int now = Math.max(best, prev + a[i]);
        prev = best; best = now;
    }
    return best;
}
''', 'O(n) time, O(1) space.')

p(5, 'Longest Palindromic Substring',
  'Find the longest substring that reads the same in both directions.',
  'Every palindrome has a centre, either a letter or the gap between two letters. Expand from each of the 2n - 1 centres.',
  '''
public String longestPalindrome(String s) {
    int start = 0, len = 0;
    for (int i = 0; i < s.length(); i++) {
        for (int j = i; j <= i + 1; j++) {          // odd and even length
            int l = i, r = j;
            while (l >= 0 && r < s.length() && s.charAt(l) == s.charAt(r)) { l--; r++; }
            if (r - l - 1 > len) { len = r - l - 1; start = l + 1; }
        }
    }
    return s.substring(start, start + len);
}
''', 'O(n²) time, O(1) space.')

p(647, 'Palindromic Substrings',
  'Count all substrings that are palindromes.',
  'Expand from each centre as in LC 5. Every successful step is one more palindrome.',
  '''
public int countSubstrings(String s) {
    int count = 0;
    for (int i = 0; i < s.length(); i++) {
        for (int j = i; j <= i + 1; j++) {
            int l = i, r = j;
            while (l >= 0 && r < s.length() && s.charAt(l) == s.charAt(r)) { count++; l--; r++; }
        }
    }
    return count;
}
''', 'O(n²) time, O(1) space.')

p(91, 'Decode Ways',
  'A = 1 to Z = 26. In how many ways can a string of digits be decoded?',
  'The ways to decode the first i digits: add the previous count if the last digit is not 0, and add the one before that if the last two digits are between 10 and 26.',
  '''
public int numDecodings(String s) {
    int prev2 = 1, prev1 = s.charAt(0) == '0' ? 0 : 1;
    for (int i = 1; i < s.length(); i++) {
        int now = 0;
        if (s.charAt(i) != '0') now += prev1;
        int two = Integer.parseInt(s.substring(i - 1, i + 1));
        if (two >= 10 && two <= 26) now += prev2;
        prev2 = prev1; prev1 = now;
    }
    return prev1;
}
''', 'O(n) time, O(1) space.')

p(309, 'Best Time to Buy and Sell Stock with Cooldown',
  'Buy and sell as often as you like, but wait one day after each sale.',
  'Track three states for each day: holding a share, just sold, or resting and free to buy. Each state follows from the states of the day before.',
  '''
public int maxProfit(int[] prices) {
    int hold = Integer.MIN_VALUE, sold = 0, rest = 0;
    for (int p : prices) {
        int newHold = Math.max(hold, rest - p);     // keep, or buy after resting
        int newRest = Math.max(rest, sold);
        sold = hold == Integer.MIN_VALUE ? 0 : hold + p;
        hold = newHold; rest = newRest;
    }
    return Math.max(sold, rest);
}
''', 'O(n) time, O(1) space.')

p(518, 'Coin Change II',
  'In how many ways can the coins make the amount? Each coin can be used any number of times.',
  'Loop over the **coins** outside and the amounts inside. Then each combination is counted once. With the loops the other way round, 1+2 and 2+1 would count as two.',
  '''
public int change(int amount, int[] coins) {
    int[] ways = new int[amount + 1];
    ways[0] = 1;
    for (int coin : coins)
        for (int a = coin; a <= amount; a++) ways[a] += ways[a - coin];
    return ways[amount];
}
''', 'O(coins · amount) time, O(amount) space.')

p(494, 'Target Sum',
  'Put + or - in front of each number. In how many ways is the result the target?',
  'Let P be the numbers with +. Then `P - (sum - P) = target`, so `P = (sum + target) / 2`. The question becomes: how many subsets add up to P? Go through the sums downwards so each number is used once.',
  '''
public int findTargetSumWays(int[] nums, int target) {
    int sum = Arrays.stream(nums).sum();
    if (Math.abs(target) > sum || (sum + target) % 2 != 0) return 0;
    int p = (sum + target) / 2;
    int[] ways = new int[p + 1];
    ways[0] = 1;
    for (int n : nums)
        for (int s = p; s >= n; s--) ways[s] += ways[s - n];
    return ways[p];
}
''', 'O(n · sum) time, O(sum) space.')

p(97, 'Interleaving String',
  'Can s3 be made by mixing s1 and s2 while keeping the letter order of each?',
  '`dp[j]` says whether the first i letters of s1 and the first j letters of s2 can form the first i + j letters of s3. The last letter came from s1 or from s2.',
  '''
public boolean isInterleave(String s1, String s2, String s3) {
    int m = s1.length(), n = s2.length();
    if (m + n != s3.length()) return false;
    boolean[] dp = new boolean[n + 1];
    for (int i = 0; i <= m; i++) {
        for (int j = 0; j <= n; j++) {
            if (i == 0 && j == 0) { dp[j] = true; continue; }
            char c = s3.charAt(i + j - 1);
            boolean fromS1 = i > 0 && dp[j] && s1.charAt(i - 1) == c;
            boolean fromS2 = j > 0 && dp[j - 1] && s2.charAt(j - 1) == c;
            dp[j] = fromS1 || fromS2;
        }
    }
    return dp[n];
}
''', 'O(m · n) time, O(n) space.')

# --------------------------------------------------------------------- greedy and intervals
p(45, 'Jump Game II',
  'Each number is the longest jump from that position. Reach the last index with the fewest jumps.',
  'Think in levels as in BFS. `end` is how far the current number of jumps reaches. When you arrive there, one more jump takes you to the farthest index seen so far.',
  '''
public int jump(int[] a) {
    int jumps = 0, end = 0, far = 0;
    for (int i = 0; i < a.length - 1; i++) {
        far = Math.max(far, i + a[i]);
        if (i == end) { jumps++; end = far; }
    }
    return jumps;
}
''', 'O(n) time, O(1) space.')

p(134, 'Gas Station',
  'Stations stand in a circle. At which one can you start and drive a full round? Return -1 if it is impossible.',
  'If the total gas covers the total cost there is an answer. When the tank goes below zero at station i, no station up to i can be the start, so try i + 1.',
  '''
public int canCompleteCircuit(int[] gas, int[] cost) {
    int total = 0, tank = 0, start = 0;
    for (int i = 0; i < gas.length; i++) {
        int diff = gas[i] - cost[i];
        total += diff;
        tank += diff;
        if (tank < 0) { start = i + 1; tank = 0; }
    }
    return total >= 0 ? start : -1;
}
''', 'O(n) time, O(1) space.')

p(846, 'Hand of Straights',
  'Can the cards be split into groups of `size` consecutive numbers?',
  'The smallest remaining card must start a group. Count the cards in a `TreeMap`, take the smallest and remove the whole run that begins there.',
  '''
public boolean isNStraightHand(int[] hand, int size) {
    if (hand.length % size != 0) return false;
    TreeMap<Integer, Integer> count = new TreeMap<>();
    for (int c : hand) count.merge(c, 1, Integer::sum);
    while (!count.isEmpty()) {
        int first = count.firstKey();
        for (int c = first; c < first + size; c++) {
            Integer n = count.get(c);
            if (n == null) return false;
            if (n == 1) count.remove(c); else count.put(c, n - 1);
        }
    }
    return true;
}
''', 'O(n log n) time, O(n) space.')

p(1899, 'Merge Triplets to Form Target Triplet',
  'Merging two triplets keeps the larger value at each position. Can some of them become the target?',
  'A triplet with any value above the target can never be used. From the others, check that each of the three target values appears at its position.',
  '''
public boolean mergeTriplets(int[][] triplets, int[] t) {
    boolean a = false, b = false, c = false;
    for (int[] x : triplets) {
        if (x[0] > t[0] || x[1] > t[1] || x[2] > t[2]) continue;
        a |= x[0] == t[0];
        b |= x[1] == t[1];
        c |= x[2] == t[2];
    }
    return a && b && c;
}
''', 'O(n) time, O(1) space.')

p(763, 'Partition Labels',
  'Cut a string into as many parts as possible so that each letter appears in one part only.',
  'Note the last position of each letter. A part must reach at least the last position of every letter in it. When the current index gets there, cut.',
  '''
public List<Integer> partitionLabels(String s) {
    int[] last = new int[26];
    for (int i = 0; i < s.length(); i++) last[s.charAt(i) - 'a'] = i;
    List<Integer> out = new ArrayList<>();
    int start = 0, end = 0;
    for (int i = 0; i < s.length(); i++) {
        end = Math.max(end, last[s.charAt(i) - 'a']);
        if (i == end) { out.add(end - start + 1); start = i + 1; }
    }
    return out;
}
''', 'O(n) time, O(1) space.')

p(678, 'Valid Parenthesis String',
  'A `*` can be `(`, `)` or nothing. Can the string be valid?',
  'Track the smallest and the largest possible number of open brackets. If the largest goes below zero there are too many `)`. At the end the smallest must be able to be zero.',
  '''
public boolean checkValidString(String s) {
    int min = 0, max = 0;
    for (char c : s.toCharArray()) {
        min += c == '(' ? 1 : -1;       // read * as )
        max += c == ')' ? -1 : 1;       // read * as (
        if (max < 0) return false;
        min = Math.max(min, 0);         // a * can also be empty
    }
    return min == 0;
}
''', 'O(n) time, O(1) space.')

p(57, 'Insert Interval',
  'Insert a new interval into a sorted list without overlaps, and merge where needed.',
  'Three parts: copy the intervals that end before the new one, merge all that overlap with it, then copy the rest.',
  '''
public int[][] insert(int[][] a, int[] x) {
    List<int[]> out = new ArrayList<>();
    int i = 0, start = x[0], end = x[1];
    while (i < a.length && a[i][1] < start) out.add(a[i++]);
    while (i < a.length && a[i][0] <= end) {
        start = Math.min(start, a[i][0]);
        end = Math.max(end, a[i++][1]);
    }
    out.add(new int[]{start, end});
    while (i < a.length) out.add(a[i++]);
    return out.toArray(new int[0][]);
}
''', 'O(n) time, O(n) space for the result.')

p(252, 'Meeting Rooms',
  'Can one person attend all meetings?',
  'Sort by start time. If a meeting starts before the previous one ends, they overlap.',
  '''
public boolean canAttendMeetings(int[][] a) {
    Arrays.sort(a, (x, y) -> Integer.compare(x[0], y[0]));
    for (int i = 1; i < a.length; i++) if (a[i][0] < a[i - 1][1]) return false;
    return true;
}
''', 'O(n log n) time. The extra space is only what sorting needs.')

# --------------------------------------------------------------------- matrix, maths and bits
p(48, 'Rotate Image',
  'Rotate an n×n matrix by 90 degrees clockwise, in place.',
  'Swap across the main diagonal (transpose), then reverse each row.',
  '''
public void rotate(int[][] a) {
    int n = a.length;
    for (int r = 0; r < n; r++)
        for (int c = r + 1; c < n; c++) { int t = a[r][c]; a[r][c] = a[c][r]; a[c][r] = t; }
    for (int[] row : a)
        for (int l = 0, r = n - 1; l < r; l++, r--) { int t = row[l]; row[l] = row[r]; row[r] = t; }
}
''', 'O(n²) time, O(1) space.')

p(54, 'Spiral Matrix',
  'Return all numbers of a matrix in spiral order.',
  'Keep four borders and walk right, down, left and up, moving a border in after each side. Before going left and up, check that a row or column is still there.',
  '''
public List<Integer> spiralOrder(int[][] a) {
    List<Integer> out = new ArrayList<>();
    int top = 0, bottom = a.length - 1, left = 0, right = a[0].length - 1;
    while (top <= bottom && left <= right) {
        for (int c = left; c <= right; c++) out.add(a[top][c]);
        top++;
        for (int r = top; r <= bottom; r++) out.add(a[r][right]);
        right--;
        if (top <= bottom) { for (int c = right; c >= left; c--) out.add(a[bottom][c]); bottom--; }
        if (left <= right) { for (int r = bottom; r >= top; r--) out.add(a[r][left]); left++; }
    }
    return out;
}
''', 'O(m · n) time, O(1) extra space.')

p(73, 'Set Matrix Zeroes',
  'If a cell is 0, set its whole row and column to 0, in place.',
  'Use the first row and first column as notes for "this row or column has a zero". Remember separately if they had a zero themselves, and clear them last.',
  '''
public void setZeroes(int[][] a) {
    int m = a.length, n = a[0].length;
    boolean firstRow = false, firstCol = false;
    for (int c = 0; c < n; c++) firstRow |= a[0][c] == 0;
    for (int r = 0; r < m; r++) firstCol |= a[r][0] == 0;
    for (int r = 1; r < m; r++)
        for (int c = 1; c < n; c++) if (a[r][c] == 0) a[r][0] = a[0][c] = 0;
    for (int r = 1; r < m; r++)
        for (int c = 1; c < n; c++) if (a[r][0] == 0 || a[0][c] == 0) a[r][c] = 0;
    if (firstRow) Arrays.fill(a[0], 0);
    if (firstCol) for (int[] row : a) row[0] = 0;
}
''', 'O(m · n) time, O(1) space.')

p(202, 'Happy Number',
  'Replace a number by the sum of the squares of its digits again and again. Does it reach 1?',
  'The sequence reaches 1 or runs in a cycle, so this is cycle detection. Slow and fast pointers need no set.',
  '''
public boolean isHappy(int n) {
    int slow = n, fast = next(n);
    while (fast != 1 && slow != fast) { slow = next(slow); fast = next(next(fast)); }
    return fast == 1;
}

private int next(int n) {
    int sum = 0;
    for (; n > 0; n /= 10) sum += (n % 10) * (n % 10);
    return sum;
}
''', 'O(log n) time, O(1) space.')

p(50, 'Pow(x, n)',
  'Compute x to the power of n. n may be negative.',
  'Square the base and halve the exponent, and multiply the result when the exponent is odd. Use a `long`, because `-Integer.MIN_VALUE` does not fit in an `int`.',
  '''
public double myPow(double x, int n) {
    long e = Math.abs((long) n);
    double result = 1;
    for (; e > 0; e >>= 1) {
        if ((e & 1) == 1) result *= x;
        x *= x;
    }
    return n < 0 ? 1 / result : result;
}
''', 'O(log n) time, O(1) space.')

p(43, 'Multiply Strings',
  'Multiply two numbers given as strings, without converting them to integers.',
  'As on paper: digit i times digit j adds to positions `i + j` and `i + j + 1` of the result.',
  '''
public String multiply(String a, String b) {
    int[] d = new int[a.length() + b.length()];
    for (int i = a.length() - 1; i >= 0; i--) {
        for (int j = b.length() - 1; j >= 0; j--) {
            int sum = (a.charAt(i) - '0') * (b.charAt(j) - '0') + d[i + j + 1];
            d[i + j + 1] = sum % 10;
            d[i + j] += sum / 10;
        }
    }
    StringBuilder sb = new StringBuilder();
    for (int x : d) if (sb.length() > 0 || x != 0) sb.append(x);
    return sb.length() == 0 ? "0" : sb.toString();
}
''', 'O(m · n) time, O(m + n) space.')

p(2013, 'Detect Squares',
  'Add points, then count the axis-parallel squares that a query point forms with three added points. Equal points count separately.',
  'Try every stored point as the opposite corner on the diagonal: its x and y distances to the query must be equal and not zero. Then multiply by the counts of the other two corners.',
  '''
class DetectSquares {
    private final int[][] count = new int[1001][1001];
    private final List<int[]> points = new ArrayList<>();

    public void add(int[] p) { count[p[0]][p[1]]++; points.add(p); }

    public int count(int[] q) {
        int total = 0;
        for (int[] p : points) {
            if (p[0] == q[0] || Math.abs(p[0] - q[0]) != Math.abs(p[1] - q[1])) continue;
            total += count[p[0]][q[1]] * count[q[0]][p[1]];
        }
        return total;
    }
}
''', 'O(1) to add, O(n) to count. Coordinates are at most 1000.')

p(190, 'Reverse Bits',
  'Reverse the bits of a 32-bit number.',
  'Move the result to the left and take over the lowest bit of n, 32 times. `>>>` is the shift without sign.',
  '''
public int reverseBits(int n) {
    int out = 0;
    for (int i = 0; i < 32; i++) {
        out = (out << 1) | (n & 1);
        n >>>= 1;
    }
    return out;
}
''', 'O(1): always 32 steps. The library method is `Integer.reverse(n)`.')

p(371, 'Sum of Two Integers',
  'Add two integers without + or -.',
  'XOR adds without the carry, and AND shifted left is the carry. Repeat until there is no carry.',
  '''
public int getSum(int a, int b) {
    while (b != 0) {
        int carry = (a & b) << 1;
        a ^= b;
        b = carry;
    }
    return a;
}
''', 'O(1): at most 32 rounds.')

p(7, 'Reverse Integer',
  'Reverse the digits of an int. Return 0 if the result does not fit in an int.',
  'Take the last digit and append it to the result. Check **before** multiplying whether the next step would overflow. `%` keeps the sign in Java, so negative numbers need no special case.',
  '''
public int reverse(int x) {
    int out = 0;
    for (; x != 0; x /= 10) {
        int digit = x % 10;
        if (out > Integer.MAX_VALUE / 10 || out < Integer.MIN_VALUE / 10) return 0;
        out = out * 10 + digit;
    }
    return out;
}
''', 'O(number of digits) time, O(1) space. The last digit needs no extra check: a 10-digit int starts with 1 or 2, so the reversed number ends with 1 or 2.')
