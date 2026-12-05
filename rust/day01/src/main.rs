fn main() {
    let mut counts: [usize; 1024] = [0; 1024];

    let mut nums = std::io::stdin()
        .lines()
        .filter_map(|x| x.ok())
        .map(|line| usize::from_str_radix(line.as_str(), 10))
        .filter_map(|x| x.ok())
        .filter(|x| {
            counts[*x] += 1;
            return counts[*x] == 1;
        })
        .collect::<Vec<usize>>();

    nums.sort_by(|a, b| {
        let count_a = counts[*a];
        let count_b = counts[*b];
        return count_a.cmp(&count_b);
    });

    println!(
        "{} ",
        nums[nums.len() - 1] * nums[nums.len() - 2] * nums[nums.len() - 3]
    );
    println!("{} ", nums[0] * nums[1] * nums[2]);
}
