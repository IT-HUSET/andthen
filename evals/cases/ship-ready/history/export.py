import csv


def export_csv(labels, stream):
    writer = csv.writer(stream)
    writer.writerow(["label"])
    writer.writerows([label] for label in labels)
