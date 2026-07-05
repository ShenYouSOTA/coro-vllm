import torch


def main():
    print("Hello from metatest!")
    print(torch.cuda.is_available())  # 应该返回 True
    print(torch.cuda.device_count())  # 应该显示显卡数量，通常是 1


if __name__ == "__main__":
    main()
