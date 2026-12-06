#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# Author: banhao@gmail.com
# Version: 4.0 
# Issue Date: December 06, 2026
# Release Note:

import argparse, random, re, sys, time, keyboard, os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import StaleElementReferenceException

SPEED = 0.01

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

clear_screen()

def fetch_winning_numbers(driver, lottery_type, draw_count):
    is_max = lottery_type == 'max'
    count, limit = (8, 52) if is_max else (7, 49)
    driver.get('https://lottospot.ca/draw-games/results#' + ('1' if is_max else '2'))
    driver.maximize_window()
    wait = WebDriverWait(driver, 60, ignored_exceptions=(StaleElementReferenceException,))
    collected = []
    xpath = ''
    print('\nWaiting for lottery results...')
    print('━' * 65)
    try:
        for i in range(3, 3 + draw_count):
            group = []
            for j in range(1, count + 1):
                xpath = (f'/html/body/div/div[3]/main/div[1]/div[3]/div[3]/div[2]/div/div[{i}]'
                         f'/div[1]/div[1]/div/div[2]/div/div[{j}]')
                def read_number(d):
                    element = d.find_element(By.XPATH, xpath)
                    if not element.is_displayed():
                        return False
                    match = re.fullmatch(r'(?:Bonus\s*:?\s*)?(\d{1,2})(?:\s*Bonus)?', element.text.strip(), re.I)
                    return int(match.group(1)) if match else False
                number = wait.until(read_number)
                if not 1 <= number <= limit or number in group:
                    raise ValueError(f'Invalid or duplicate number: {number}')
                group.append(number)
            collected.extend(group)
            print(f'Group {i-2}: ' + '  '.join(f'{n:02d}' for n in group[:-1]) + f'  | Bonus: {group[-1]:02d}')
        print('━' * 65)
        unique = sorted(set(collected))
        print(f'Total numbers collected: {len(collected)}')
        print(f'Unique numbers collected: {len(unique)}')
        print(f'Number array: {unique}')
        print(f'Remaining numbers: {sorted(set(range(1, limit+1))-set(unique))}')
        return unique
    except Exception as exc:
        print(f'Extraction failed: {exc}\nLast XPath: {xpath}')
        driver.save_screenshot('lotto_debug.png')
        with open('lotto_debug.html', 'w', encoding='utf-8') as f:
            f.write(driver.page_source)
        input('Press Enter to close the browser...')
        raise

def generate_numbers(history, pool, groups, number_count):
    remaining = sorted(pool - set(history))
    if len(history) < 2 or len(remaining) < number_count - 2:
        raise ValueError('Not enough numbers in one of the pools for the original sampling rule.')
    running = True
    def stop(event):
        nonlocal running
        running = False
    print('\nRandom Number Generator\nPress SPACE to stop.\n', flush=True)
    hook = keyboard.on_press_key('space', stop)
    first = True
    try:
        while first or running:
            lines = ['━' * 65]
            for i in range(groups):
                numbers = sorted(random.sample(history, 2) + random.sample(remaining, number_count - 2))
                lines.append(f'{i+1:2d} →  ' + '  '.join(f'{n:2d}' for n in numbers))
            lines.append('━' * 65)
            if not first:
                sys.stdout.write(f'\033[{groups+2}A\r')
            sys.stdout.write(''.join('\033[2K' + line + '\n' for line in lines))
            sys.stdout.flush()
            first = False
            time.sleep(SPEED)
        print('\nFinal Numbers Generated.')
    except KeyboardInterrupt:
        print('\nExit Program.')
    finally:
        keyboard.unhook(hook)

def main():
    parser = argparse.ArgumentParser(description='Only support MAX or 6/49.')
    parser.add_argument('-t', '--type', type=str.lower, choices=['max', '649'], required=True)
    args = parser.parse_args()
    while True:
        try:
            groups = int(input('Please input how many group numbers ( 1~20,default 3):').strip() or '3')
            if 1 <= groups <= 20:
                break
        except ValueError:
            pass
        print('Please input a valid number between 1 and 20.')
    is_max = args.type == 'max'
    from selenium.webdriver.edge.options import Options
    from selenium.webdriver.edge.service import Service
    edge_options = Options()
    edge_options.add_argument("--log-level=3")
    edge_options.add_argument("--disable-logging")
    edge_options.add_experimental_option(
        "excludeSwitches", ["enable-logging"]
    )
    edge_service = Service(log_output=os.devnull)
    driver = webdriver.Edge(
        service=edge_service,
        options=edge_options
    )
    try:
        history = fetch_winning_numbers(driver, args.type, 5 if is_max else 6)
    finally:
        driver.quit()
    if history is not None:
        generate_numbers(history, set(range(1, 53 if is_max else 50)), groups, 7 if is_max else 6)

if __name__ == '__main__':
    main()
