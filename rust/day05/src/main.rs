use std::{collections::HashSet, io::Read};

#[derive(Debug, Clone, Copy)]
enum Button {
    Backspace,
    Digit(u8),
    Mult(u8),
    Div(u8),
    Replace(u8, u8),
    Octal,
}

fn replace_digits(x: usize, a: usize, b: usize) -> usize {
    if x < 10 {
        if a == x {
            return b;
        } else {
            return x;
        }
    }
    let d = x % 10;
    let rest = replace_digits(x / 10, a, b);
    if d == a {
        return rest * 10 + b;
    } else {
        return rest * 10 + d;
    }
}

fn make_octal(x: usize) -> usize {
    if x < 8 {
        return x;
    }
    let d = x % 8;
    let rest = make_octal(x / 8);
    return rest * 10 + d;
}

fn button_apply(btn: Button, x: usize) -> usize {
    match btn {
        Button::Backspace => x / 10,
        Button::Digit(a) => x * 10 + usize::from(a),
        Button::Mult(a) => x * usize::from(a),
        Button::Div(a) => x / usize::from(a),
        Button::Replace(a, b) => replace_digits(x, usize::from(a), usize::from(b)),
        Button::Octal => make_octal(x),
    }
}

fn check_sequences(
    x: usize,
    btns: &[Button],
    moves: usize,
    seen: &mut HashSet<(usize, usize)>,
    reachable: &mut HashSet<usize>,
) -> usize {
    if seen.contains(&(x, moves)) {
        return 0;
    }
    reachable.insert(x);
    seen.insert((x, moves));
    if moves == 0 {
        // for _ in 0..(3 - moves) {
        //     print!("\t");
        // }
        // println!("{}", x);
        return x;
    }
    let mut result = 0;
    for btn in btns {
        let y = button_apply(*btn, x);
        // for _ in 0..(3 - moves) {
        //     print!("\t");
        // }
        // println!("{:?}={}", btn, y);
        result += check_sequences(y, btns, moves - 1, seen, reachable);
    }
    return result;
}

fn part2(x: usize, btns: &[Button], reachable: &mut HashSet<usize>) -> usize {
    if x >= 10_000 {
        return 0;
    }
    if reachable.contains(&x) {
        return 0;
    }
    reachable.insert(x);
    let mut result = x;
    for btn in btns {
        let y = button_apply(*btn, x);
        // for _ in 0..(3 - moves) {
        //     print!("\t");
        // }
        // println!("{:?}={}", btn, y);
        result += part2(y, btns, reachable);
    }
    return result;
}

fn main() {
    let mut buf: [u8; 1024] = [0; 1024];
    let result = std::io::stdin().read(buf.as_mut_slice());
    if result.is_err() {
        return;
    }
    let len = result.unwrap();
    let mut bytes = &buf[0..len];
    let mut buttons: [Button; 16] = [const { Button::Backspace }; 16];
    let mut buttons_count: usize = 0;
    loop {
        while bytes.len() > 0 && bytes[0].is_ascii_whitespace() {
            bytes = &bytes[1..];
        }
        if bytes.len() < 3 || bytes[0] != b'[' {
            break;
        }
        if bytes.starts_with(b"[bksp]") {
            buttons[buttons_count] = Button::Backspace;
            buttons_count += 1;
            bytes = &bytes[b"[bksp]".len()..];
            continue;
        }
        if bytes.starts_with(b"[oct]") {
            buttons[buttons_count] = Button::Octal;
            buttons_count += 1;
            bytes = &bytes[b"[oct]".len()..];
            continue;
        }
        if bytes[2] == b']' && bytes[1].is_ascii_digit() {
            let digit = bytes[1] - b'0';
            buttons[buttons_count] = Button::Digit(digit);
            buttons_count += 1;
            bytes = &bytes[3..];
            continue;
        }
        if bytes.len() < 4 {
            break;
        }
        if bytes[1] == b'*' && bytes[3] == b']' && bytes[2].is_ascii_digit() {
            let dig = bytes[2] - b'0';
            buttons[buttons_count] = Button::Mult(dig);
            buttons_count += 1;
            bytes = &bytes[b"[*X]".len()..];
            continue;
        }
        if bytes[1] == b'/' && bytes[3] == b']' && bytes[2].is_ascii_digit() {
            let dig = bytes[2] - b'0';
            buttons[buttons_count] = Button::Div(dig);
            buttons_count += 1;
            bytes = &bytes[b"[/X]".len()..];
            continue;
        }
        if bytes.len() < b"[X->Y]".len() {
            break;
        }
        if bytes[0] != b'['
            || !bytes[1].is_ascii_digit()
            || bytes[2] != b'-'
            || bytes[3] != b'>'
            || !bytes[4].is_ascii_digit()
            || bytes[5] != b']'
        {
            break;
        }
        let x = bytes[1] - b'0';
        let y = bytes[4] - b'0';
        buttons[buttons_count] = Button::Replace(x, y);
        buttons_count += 1;
        bytes = &bytes[b"[X->Y]".len()..];
    }

    for i in 0..buttons_count {
        println!("{:?}", buttons[i]);
    }

    let mut seen = HashSet::<(usize, usize)>::new();
    let mut reachable = HashSet::<usize>::new();
    let result2 = check_sequences(0, &buttons[0..buttons_count], 3, &mut seen, &mut reachable);
    let mut result = 0;
    let mut nums: Vec<usize> = reachable.iter().map(|x| *x).collect();
    nums.sort();
    println!("{:?}", nums);
    for x in reachable.iter() {
        result += x;
    }
    println!("result = {}", result);
    println!("{}", replace_digits(5, 0, 8));
    reachable.clear();
    let result3 = part2(0, &buttons[0..buttons_count], &mut reachable);
    let result4: usize = reachable.iter().map(|x| *x).sum();
    println!("result3: {}", result3);
    println!("result4: {}", result4);
}
